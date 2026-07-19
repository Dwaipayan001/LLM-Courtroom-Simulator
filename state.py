from langchain.agents import AgentState
from typing import Any, List,Optional
from langchain_core.messages import BaseMessage
from langchain.chat_models.base import BaseChatModel



class LLMCouncilState(AgentState):
    session_id: str
    user_query: str
    context: str | None = None

    debate_history: list[dict] = []

    round_index: int = 0
    max_rounds: int = 2

    final_verdict: str | None = None
