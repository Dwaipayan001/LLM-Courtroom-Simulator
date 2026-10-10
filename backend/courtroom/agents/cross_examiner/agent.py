from __future__ import annotations

from pathlib import Path

from deepagents import create_deep_agent
from langchain_core.language_models.chat_models import BaseChatModel

from courtroom.agents.common import (
    READ_ONLY_ROLE_PERMISSIONS,
    role_backend,
    structured_strategy,
)
from courtroom.agents.cross_examiner.prompt import SYSTEM_PROMPT
from courtroom.agents.cross_examiner.tools import create_tools
from courtroom.domain.models import CrossExamination
from courtroom.services.retrieval import LegalResearchService

ROLE_DIR = Path(__file__).resolve().parent


def create_cross_examiner(
    model: BaseChatModel,
    research: LegalResearchService,
    record_provider,
):
    return create_deep_agent(
        name="cross_examiner",
        model=model,
        system_prompt=SYSTEM_PROMPT,
        tools=create_tools(research, record_provider),
        skills=["/skills/"],
        backend=role_backend(ROLE_DIR),
        permissions=READ_ONLY_ROLE_PERMISSIONS,
        response_format=structured_strategy(CrossExamination),
    )
