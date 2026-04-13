
import logging
import time
from fastapi import APIRouter, HTTPException
from app.models import ChatRequest, ChatResponse, HealthResponse
from app.agent.graph import agent

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Process a user question about a country and return an AI-generated answer.

    The agent pipeline:
    1. Identifies the intent (country + requested fields)
    2. Fetches data from the REST Countries API
    3. Synthesizes a natural language answer
    """
    start_time = time.time()
    logger.info(f"Received query: {request.query}")

    try:
        result = await agent.ainvoke(
            {
                "query": request.query,
                "country": None,
                "requested_fields": [],
                "api_data": None,
                "error": None,
                "answer": "",
            }
        )

        elapsed = time.time() - start_time
        logger.info(f"Agent completed in {elapsed:.2f}s")

        return ChatResponse(
            answer=result.get("answer", "I wasn't able to process your question."),
            country=result.get("country"),
            fields_retrieved=result.get("requested_fields", []),
            error=result.get("error") is not None,
        )

    except Exception as e:
        elapsed = time.time() - start_time
        logger.error(f"Agent failed after {elapsed:.2f}s: {e}")
        raise HTTPException(
            status_code=500,
            detail="An internal error occurred. Please try again.",
        )


@router.get("/api/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse()
