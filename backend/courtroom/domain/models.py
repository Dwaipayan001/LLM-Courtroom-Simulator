from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from typing import Any, Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


def utc_now() -> datetime:
    return datetime.now(UTC)


class CaseStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Holding(StrEnum):
    PERMISSIBLE = "PERMISSIBLE"
    IMPERMISSIBLE = "IMPERMISSIBLE"
    CONDITIONALLY_PERMISSIBLE = "CONDITIONALLY PERMISSIBLE"


class SourceCitation(BaseModel):
    source: str
    page: int | None = None
    excerpt: str = Field(min_length=1, max_length=800)


class LegalArgument(BaseModel):
    model_config = ConfigDict(extra="forbid")

    summary: str
    argument: str
    key_claims: list[str] = Field(default_factory=list)
    citations: list[SourceCitation] = Field(default_factory=list)


class CrossExamination(BaseModel):
    model_config = ConfigDict(extra="forbid")

    summary: str
    prosecution_weaknesses: list[str] = Field(default_factory=list)
    defence_weaknesses: list[str] = Field(default_factory=list)
    questions_for_the_record: list[str] = Field(default_factory=list)
    citations: list[SourceCitation] = Field(default_factory=list)


class Verdict(BaseModel):
    model_config = ConfigDict(extra="forbid")

    issue: str
    summary_of_arguments: str
    legal_analysis: str
    holding: Holding
    conclusion: str
    citations: list[SourceCitation] = Field(default_factory=list)


class DebateRound(BaseModel):
    number: int = Field(ge=1)
    prosecutor: LegalArgument | None = None
    defence: LegalArgument | None = None
    cross_examination: CrossExamination | None = None


class CaseRecord(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    question: str = Field(min_length=3, max_length=4000)
    max_rounds: int = Field(default=2, ge=1, le=5)
    status: CaseStatus = CaseStatus.PENDING
    current_round: int = 0
    rounds: list[DebateRound] = Field(default_factory=list)
    verdict: Verdict | None = None
    error: str | None = None
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class CaseCreate(BaseModel):
    question: str = Field(min_length=3, max_length=4000)
    max_rounds: int = Field(default=2, ge=1, le=5)


class CaseEvent(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    case_id: UUID
    type: Literal[
        "case.started",
        "round.started",
        "argument.completed",
        "cross_examination.completed",
        "verdict.completed",
        "case.completed",
        "case.failed",
        "case.cancelled",
        "stream.closed",
    ]
    role: Literal["prosecutor", "defence", "cross_examiner", "judge"] | None = None
    round_number: int | None = None
    data: dict[str, Any] = Field(default_factory=dict)
    occurred_at: datetime = Field(default_factory=utc_now)
