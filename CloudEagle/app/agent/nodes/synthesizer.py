
import logging
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
from app.agent.state import AgentState
from app.config import get_settings

logger = logging.getLogger(__name__)

SYNTHESIS_SYSTEM_PROMPT = """You are a friendly and knowledgeable Country Information Assistant.

Your job is to compose a clear, natural, and accurate answer based ONLY on the data provided below. 

Rules:
- ONLY use the data provided. Do NOT add any information that is not in the data.
- Be conversational but concise.
- Format numbers nicely (e.g., use commas for large numbers).
- If the data contains a flag URL, mention it but don't display raw URLs — say something like "You can view their flag here."
- If data is missing or partial, acknowledge what's available and note what's missing.
- Do NOT hallucinate or make up any facts.
- Keep the response to 2-4 sentences for simple queries, or a short paragraph for complex ones.
- Use proper formatting: bold country names, use bullet points for multiple facts if needed.
"""


async def synthesize_answer(state: AgentState) -> dict:
    """Compose a natural language answer from the retrieved data or error.

    If an error exists in the state, generates a helpful error response.
    Otherwise, uses the LLM to compose an answer grounded in the API data.

    Args:
        state: The current agent state with api_data, error, and original query.

    Returns:
        Dict with the final answer string.
    """
    error = state.get("error")
    query = state["query"]

    # If there's an error, return it as a friendly message
    if error:
        logger.info(f"Synthesizing error response: {error}")
        return {"answer": error}

    api_data = state.get("api_data", {})
    country = state.get("country", "Unknown")

    if not api_data:
        return {
            "answer": "I wasn't able to find any data for your query. Please try asking about a specific country."
        }

    logger.info(f"Synthesizing answer for {country} with {len(api_data)} data fields")

    settings = get_settings()

    try:
        llm = ChatGoogleGenerativeAI(
            model=settings.MODEL_NAME,
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=0.3,
        )

        # Build the data context for the LLM
        data_lines = []
        for key, value in api_data.items():
            if key.startswith("_"):
                continue
            data_lines.append(f"- {key}: {value}")

        data_context = "\n".join(data_lines)
        actual_name = api_data.get("_country_name", country)

        user_prompt = f"""User's question: {query}

Country: {actual_name}
Retrieved data:
{data_context}

Compose a natural, accurate answer based ONLY on the data above."""

        messages = [
            SystemMessage(content=SYNTHESIS_SYSTEM_PROMPT),
            HumanMessage(content=user_prompt),
        ]

        response = await llm.ainvoke(messages)
        answer = response.content.strip()

        logger.info(f"Answer synthesized successfully:\n{answer}")
        return {"answer": answer}

    except Exception as e:
        logger.error(f"Answer synthesis failed: {e}")
        # Fallback: construct a basic answer from the data directly
        fallback_lines = [f"Here's what I found about **{country}**:"]
        for key, value in api_data.items():
            if key.startswith("_"):
                continue
            fallback_lines.append(f"• **{key.replace('_', ' ').title()}**: {value}")

        return {"answer": "\n".join(fallback_lines)}
