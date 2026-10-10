from __future__ import annotations

from collections.abc import Callable

from langchain_core.tools import BaseTool, tool

from courtroom.services.retrieval import LegalResearchService


def build_legal_research_tool(
    research: LegalResearchService,
    *,
    name: str = "search_legal_record",
    description: str = (
        "Search the admitted legal source and return passages with page references."
    ),
) -> BaseTool:
    @tool(name, description=description)
    async def search_legal_record(query: str) -> str:
        passages = await research.search(query)
        return "\n\n---\n\n".join(passage.render() for passage in passages)

    return search_legal_record


def build_record_tool(
    record_provider: Callable[[], str],
    *,
    name: str = "inspect_court_record",
    description: str = "Read the official case question and proceedings available to this role.",
) -> BaseTool:
    @tool(name, description=description)
    def inspect_court_record() -> str:
        return record_provider()

    return inspect_court_record
