"""Agent state definition for the LangGraph workflow."""

from __future__ import annotations

from typing import TypedDict, Optional, List


class AgentState(TypedDict):
    """Shared state passed between all nodes in the agent graph.

    Attributes:
        query: The original user question.
        country: The country name extracted from the query.
        requested_fields: List of data fields the user is asking about.
        api_data: Raw data retrieved from the REST Countries API.
        error: Error message if something went wrong.
        answer: The final synthesized natural language answer.
    """

    query: str
    country: Optional[str]
    requested_fields: List[str]
    api_data: Optional[dict]
    error: Optional[str]
    answer: str
