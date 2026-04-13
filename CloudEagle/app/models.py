
from __future__ import annotations

from typing import Optional, List
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):

    query: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="The user's natural language question about a country.",
        examples=["What is the population of Germany?"],
    )


class ChatResponse(BaseModel):

    answer: str = Field(description="The agent's natural language answer.")
    country: Optional[str] = Field(
        default=None, description="The country identified from the query."
    )
    fields_retrieved: List[str] = Field(
        default_factory=list,
        description="The data fields that were retrieved from the API.",
    )
    error: bool = Field(
        default=False, description="Whether an error occurred during processing."
    )


class HealthResponse(BaseModel):

    status: str = "ok"
    service: str = "country-info-agent"
