from __future__ import annotations

import inspect
from collections.abc import Awaitable, Callable
from typing import Any
from uuid import UUID

from langgraph.graph import END, START, StateGraph

from courtroom.agents.common import extract_structured_response, render_record
from courtroom.agents.suite import CourtroomAgentSuite
from courtroom.domain.models import (
    CaseEvent,
    CrossExamination,
    DebateRound,
    LegalArgument,
    Verdict,
)
from courtroom.domain.state import CourtroomState

EventSink = Callable[[CaseEvent], Awaitable[None]]


async def _noop_event_sink(_: CaseEvent) -> None:
    return None


def _record_snapshot(state: CourtroomState) -> str:
    return render_record(
        {
            "question": state["question"],
            "current_round": state["round_index"] + 1,
            "completed_and_current_rounds": [
                item.model_dump(mode="json") for item in state["rounds"]
            ],
        }
    )


async def _invoke(agent: Any, message: str) -> dict[str, Any]:
    if hasattr(agent, "ainvoke"):
        return await agent.ainvoke(
            {"messages": [{"role": "user", "content": message}]},
            config={"recursion_limit": 60},
        )
    result = agent.invoke({"messages": [{"role": "user", "content": message}]})
    return await result if inspect.isawaitable(result) else result


def build_courtroom_graph(
    agents: CourtroomAgentSuite,
    event_sink: EventSink = _noop_event_sink,
):
    async def prosecutor_node(state: CourtroomState) -> dict[str, Any]:
        round_number = state["round_index"] + 1
        rounds = [item.model_copy(deep=True) for item in state["rounds"]]
        rounds.append(DebateRound(number=round_number))
        working_state = {**state, "rounds": rounds}
        agents.record.set(_record_snapshot(working_state))
        await event_sink(
            CaseEvent(
                case_id=UUID(state["case_id"]),
                type="round.started",
                round_number=round_number,
            )
        )
        result = await _invoke(
            agents.prosecutor,
            f"Use the build-prosecution skill for round {round_number}. "
            "Inspect the official court record and search the admitted legal source before "
            f"submitting your argument. The question is: {state['question']}",
        )
        argument = extract_structured_response(result, LegalArgument)
        rounds[-1].prosecutor = argument
        await event_sink(
            CaseEvent(
                case_id=UUID(state["case_id"]),
                type="argument.completed",
                role="prosecutor",
                round_number=round_number,
                data=argument.model_dump(mode="json"),
            )
        )
        return {"rounds": rounds, "prosecutor_argument": argument}

    async def defence_node(state: CourtroomState) -> dict[str, Any]:
        round_number = state["round_index"] + 1
        rounds = [item.model_copy(deep=True) for item in state["rounds"]]
        agents.record.set(_record_snapshot({**state, "rounds": rounds}))
        result = await _invoke(
            agents.defence,
            f"Use the build-defence skill for round {round_number}. Inspect the official record, "
            "answer the prosecution, and search the admitted legal source before submitting your "
            f"argument. The question is: {state['question']}",
        )
        argument = extract_structured_response(result, LegalArgument)
        rounds[-1].defence = argument
        await event_sink(
            CaseEvent(
                case_id=UUID(state["case_id"]),
                type="argument.completed",
                role="defence",
                round_number=round_number,
                data=argument.model_dump(mode="json"),
            )
        )
        return {"rounds": rounds, "defence_argument": argument}

    async def cross_examiner_node(state: CourtroomState) -> dict[str, Any]:
        round_number = state["round_index"] + 1
        rounds = [item.model_copy(deep=True) for item in state["rounds"]]
        agents.record.set(_record_snapshot({**state, "rounds": rounds}))
        result = await _invoke(
            agents.cross_examiner,
            f"Use the test-arguments skill for round {round_number}. Inspect both arguments in "
            "the official record and verify any disputed source claim. Remain neutral. "
            f"The question is: {state['question']}",
        )
        examination = extract_structured_response(result, CrossExamination)
        rounds[-1].cross_examination = examination
        await event_sink(
            CaseEvent(
                case_id=UUID(state["case_id"]),
                type="cross_examination.completed",
                role="cross_examiner",
                round_number=round_number,
                data=examination.model_dump(mode="json"),
            )
        )
        return {"rounds": rounds, "cross_examination": examination}

    def increment_round(state: CourtroomState) -> dict[str, Any]:
        return {
            "round_index": state["round_index"] + 1,
            "prosecutor_argument": None,
            "defence_argument": None,
            "cross_examination": None,
        }

    def route_after_round(state: CourtroomState) -> str:
        return "prosecutor" if state["round_index"] < state["max_rounds"] else "judge"

    async def judge_node(state: CourtroomState) -> dict[str, Any]:
        agents.record.set(_record_snapshot(state))
        result = await _invoke(
            agents.judge,
            "Use the decide-case skill. Inspect the complete official record, verify controlling "
            "source passages, and issue the required structured verdict for this question: "
            f"{state['question']}",
        )
        verdict = extract_structured_response(result, Verdict)
        await event_sink(
            CaseEvent(
                case_id=UUID(state["case_id"]),
                type="verdict.completed",
                role="judge",
                data=verdict.model_dump(mode="json"),
            )
        )
        return {"verdict": verdict}

    builder = StateGraph(CourtroomState)
    builder.add_node("prosecutor", prosecutor_node)
    builder.add_node("defence", defence_node)
    builder.add_node("cross_examiner", cross_examiner_node)
    builder.add_node("increment_round", increment_round)
    builder.add_node("judge", judge_node)
    builder.add_edge(START, "prosecutor")
    builder.add_edge("prosecutor", "defence")
    builder.add_edge("defence", "cross_examiner")
    builder.add_edge("cross_examiner", "increment_round")
    builder.add_conditional_edges(
        "increment_round",
        route_after_round,
        {"prosecutor": "prosecutor", "judge": "judge"},
    )
    builder.add_edge("judge", END)
    return builder.compile()
