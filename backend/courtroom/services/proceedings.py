from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable
from uuid import UUID

from courtroom.agents.models import RoleModels
from courtroom.agents.suite import create_agent_suite
from courtroom.domain.models import (
    CaseCreate,
    CaseEvent,
    CaseRecord,
    CaseStatus,
    CrossExamination,
    DebateRound,
    LegalArgument,
    Verdict,
)
from courtroom.domain.state import CourtroomState
from courtroom.orchestration.graph import build_courtroom_graph
from courtroom.repositories.cases import CaseRepository
from courtroom.services.events import CaseEventBroker
from courtroom.services.retrieval import LegalResearchService

logger = logging.getLogger(__name__)


class CaseConflictError(RuntimeError):
    pass


class ProceedingService:
    def __init__(
        self,
        repository: CaseRepository,
        events: CaseEventBroker,
        models_factory: Callable[[], RoleModels],
        research: LegalResearchService,
    ) -> None:
        self.repository = repository
        self.events = events
        self.models_factory = models_factory
        self.research = research
        self._tasks: dict[UUID, asyncio.Task[None]] = {}
        self._task_lock = asyncio.Lock()

    async def create_case(self, request: CaseCreate) -> CaseRecord:
        return await self.repository.create(
            CaseRecord(question=request.question, max_rounds=request.max_rounds)
        )

    async def get_case(self, case_id: UUID) -> CaseRecord:
        return await self.repository.get(case_id)

    async def start(self, case_id: UUID) -> CaseRecord:
        async with self._task_lock:
            case = await self.repository.get(case_id)
            if case.status is not CaseStatus.PENDING:
                raise CaseConflictError(
                    f"Case {case_id} cannot start from status {case.status.value}"
                )
            case.status = CaseStatus.RUNNING
            case.error = None
            await self.repository.save(case)
            task = asyncio.create_task(self._run(case_id), name=f"case-{case_id}")
            self._tasks[case_id] = task
        return case

    async def cancel(self, case_id: UUID) -> CaseRecord:
        async with self._task_lock:
            case = await self.repository.get(case_id)
            task = self._tasks.get(case_id)
            if case.status is not CaseStatus.RUNNING or task is None:
                raise CaseConflictError(f"Case {case_id} is not running")
            task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
        return await self.repository.get(case_id)

    async def close(self) -> None:
        async with self._task_lock:
            tasks = tuple(self._tasks.values())
            for task in tasks:
                task.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

    async def _run(self, case_id: UUID) -> None:
        case = await self.repository.get(case_id)
        await self._emit(CaseEvent(case_id=case_id, type="case.started"))
        try:
            agents = create_agent_suite(self.models_factory(), self.research)
            graph = build_courtroom_graph(agents, self._emit)
            initial_state: CourtroomState = {
                "case_id": str(case.id),
                "question": case.question,
                "max_rounds": case.max_rounds,
                "round_index": 0,
                "rounds": [],
                "prosecutor_argument": None,
                "defence_argument": None,
                "cross_examination": None,
                "verdict": None,
            }
            result = await graph.ainvoke(initial_state)
            case = await self.repository.get(case_id)
            case.rounds = [DebateRound.model_validate(item) for item in result["rounds"]]
            case.current_round = result["round_index"]
            case.verdict = Verdict.model_validate(result["verdict"])
            case.status = CaseStatus.COMPLETED
            await self.repository.save(case)
            await self._emit(CaseEvent(case_id=case_id, type="case.completed"))
        except asyncio.CancelledError:
            case = await self.repository.get(case_id)
            case.status = CaseStatus.CANCELLED
            await self.repository.save(case)
            await self._emit(CaseEvent(case_id=case_id, type="case.cancelled"))
            raise
        except Exception as exc:
            logger.exception("Proceeding failed for case %s", case_id)
            case = await self.repository.get(case_id)
            case.status = CaseStatus.FAILED
            case.error = str(exc)
            await self.repository.save(case)
            await self._emit(
                CaseEvent(case_id=case_id, type="case.failed", data={"error": str(exc)})
            )
        finally:
            async with self._task_lock:
                self._tasks.pop(case_id, None)

    async def _emit(self, event: CaseEvent) -> None:
        await self._apply_event(event)
        await self.events.publish(event)

    async def _apply_event(self, event: CaseEvent) -> None:
        if event.round_number is None and event.type != "verdict.completed":
            return
        case = await self.repository.get(event.case_id)
        if event.round_number is not None:
            while len(case.rounds) < event.round_number:
                case.rounds.append(DebateRound(number=len(case.rounds) + 1))
            case.current_round = event.round_number
            current = case.rounds[event.round_number - 1]
            if event.type == "argument.completed" and event.role == "prosecutor":
                current.prosecutor = LegalArgument.model_validate(event.data)
            elif event.type == "argument.completed" and event.role == "defence":
                current.defence = LegalArgument.model_validate(event.data)
            elif event.type == "cross_examination.completed":
                current.cross_examination = CrossExamination.model_validate(event.data)
        elif event.type == "verdict.completed":
            case.verdict = Verdict.model_validate(event.data)
        await self.repository.save(case)
