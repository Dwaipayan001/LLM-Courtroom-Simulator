from collections.abc import Callable

from langchain_core.tools import BaseTool

from courtroom.agents.toolkit import build_legal_research_tool, build_record_tool
from courtroom.services.retrieval import LegalResearchService


def create_tools(
    research: LegalResearchService, record_provider: Callable[[], str]
) -> list[BaseTool]:
    return [
        build_legal_research_tool(
            research,
            name="find_permissive_authority",
            description=(
                "Search the admitted source for grants of power, discretion, exceptions, and "
                "procedural compliance. Returns page-grounded passages."
            ),
        ),
        build_record_tool(
            record_provider,
            name="inspect_defence_record",
            description="Read the official proceedings visible to defence.",
        ),
    ]
