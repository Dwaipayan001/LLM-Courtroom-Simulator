from __future__ import annotations

import asyncio
from uuid import uuid4

from courtroom.agents.suite import CourtroomAgentSuite, MutableCourtRecord
from courtroom.domain.models import (
    CrossExamination,
    Holding,
    LegalArgument,
    Verdict,
)
from courtroom.orchestration.graph import build_courtroom_graph


class StubAgent:
    def __init__(self, responses: list[object]) -> None:
        self._responses = responses
        self.calls = 0

    async def ainvoke(self, *_args, **_kwargs):
        response = self._responses[self.calls]
        self.calls += 1
        return {"structured_response": response}


def argument(label: str) -> LegalArgument:
    return LegalArgument(summary=label, argument=f"{label} argument", key_claims=[label])


def test_graph_runs_all_roles_for_each_round_then_judges() -> None:
    asyncio.run(_run_graph_test())


async def _run_graph_test() -> None:
    prosecutor = StubAgent([argument("p1"), argument("p2")])
    defence = StubAgent([argument("d1"), argument("d2")])
    cross = StubAgent(
        [
            CrossExamination(summary="c1"),
            CrossExamination(summary="c2"),
        ]
    )
    judge = StubAgent(
        [
            Verdict(
                issue="authority",
                summary_of_arguments="both sides",
                legal_analysis="analysis",
                holding=Holding.CONDITIONALLY_PERMISSIBLE,
                conclusion="conditions apply",
            )
        ]
    )
    agents = CourtroomAgentSuite(
        prosecutor=prosecutor,
        defence=defence,
        cross_examiner=cross,
        judge=judge,
        record=MutableCourtRecord(),
    )
    events = []

    async def capture(event):
        events.append(event)

    graph = build_courtroom_graph(agents, capture)
    result = await graph.ainvoke(
        {
            "case_id": str(uuid4()),
            "question": "May the executive act?",
            "max_rounds": 2,
            "round_index": 0,
            "rounds": [],
            "prosecutor_argument": None,
            "defence_argument": None,
            "cross_examination": None,
            "verdict": None,
        }
    )

    assert result["round_index"] == 2
    assert [item.prosecutor.summary for item in result["rounds"]] == ["p1", "p2"]
    assert result["verdict"].holding is Holding.CONDITIONALLY_PERMISSIBLE
    assert prosecutor.calls == defence.calls == cross.calls == 2
    assert judge.calls == 1
    assert [event.type for event in events].count("argument.completed") == 4
