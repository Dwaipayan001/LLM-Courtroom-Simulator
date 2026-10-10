from __future__ import annotations

from typing import TypedDict

from courtroom.domain.models import CrossExamination, DebateRound, LegalArgument, Verdict


class CourtroomState(TypedDict):
    case_id: str
    question: str
    max_rounds: int
    round_index: int
    rounds: list[DebateRound]
    prosecutor_argument: LegalArgument | None
    defence_argument: LegalArgument | None
    cross_examination: CrossExamination | None
    verdict: Verdict | None
