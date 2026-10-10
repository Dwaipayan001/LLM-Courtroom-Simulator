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
            name="verify_controlling_authority",
            description=(
                "Verify potentially controlling text in the admitted source before issuing a "
                "holding. Returns page-grounded passages."
            ),
        ),
        build_record_tool(
            record_provider,
            name="inspect_complete_record",
            description="Read the complete official proceeding before judgment.",
        ),
    ]
