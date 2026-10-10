from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from courtroom.agents.cross_examiner import create_cross_examiner
from courtroom.agents.defence import create_defence
from courtroom.agents.judge import create_judge
from courtroom.agents.models import RoleModels
from courtroom.agents.prosecutor import create_prosecutor
from courtroom.services.retrieval import LegalResearchService


class MutableCourtRecord:
    """A case-local view used by role tools; never shared between proceedings."""

    def __init__(self) -> None:
        self._content = "The official record is not yet available."

    def set(self, content: str) -> None:
        self._content = content

    def get(self) -> str:
        return self._content


@dataclass(slots=True)
class CourtroomAgentSuite:
    prosecutor: Any
    defence: Any
    cross_examiner: Any
    judge: Any
    record: MutableCourtRecord


def create_agent_suite(
    models: RoleModels,
    research: LegalResearchService,
) -> CourtroomAgentSuite:
    record = MutableCourtRecord()
    return CourtroomAgentSuite(
        prosecutor=create_prosecutor(models.prosecutor, research, record.get),
        defence=create_defence(models.defence, research, record.get),
        cross_examiner=create_cross_examiner(models.cross_examiner, research, record.get),
        judge=create_judge(models.judge, research, record.get),
        record=record,
    )
