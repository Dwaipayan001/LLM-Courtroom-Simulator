from __future__ import annotations

from dataclasses import dataclass

from langchain_core.language_models.chat_models import BaseChatModel

from courtroom.core.config import Settings


@dataclass(frozen=True, slots=True)
class RoleModels:
    prosecutor: BaseChatModel
    defence: BaseChatModel
    cross_examiner: BaseChatModel
    judge: BaseChatModel


def create_role_models(settings: Settings) -> RoleModels:
    # Provider imports stay lazy so health checks and OpenAPI remain available even when
    # an optional provider package or credential is not ready. A proceeding fails clearly
    # at start rather than preventing the API process from booting.
    from langchain_openai import ChatOpenAI

    return RoleModels(
        prosecutor=ChatOpenAI(model=settings.prosecutor_model, use_responses_api=True),
        defence=ChatOpenAI(model=settings.defence_model, use_responses_api=True),
        cross_examiner=ChatOpenAI(model=settings.cross_model, use_responses_api=True),
        judge=ChatOpenAI(model=settings.judge_model, use_responses_api=True),
    )
