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
            name="verify_disputed_authority",
            description=(
                "Verify a disputed claim against the admitted source and return page-grounded "
                "passages without favoring either side."
            ),
        ),
        build_record_tool(
            record_provider,
            name="inspect_arguments_under_review",
            description="Read both sides' official arguments for neutral examination.",
        ),
    ]
