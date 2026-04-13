
import json
import logging
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
from app.agent.state import AgentState
from app.config import get_settings

logger = logging.getLogger(__name__)

INTENT_SYSTEM_PROMPT = """You are an intent extraction system for a Country Information Agent.

Your job is to analyze the user's question and extract:
1. The country name they are asking about
2. The specific data fields they want to know

Respond ONLY with a valid JSON object in this exact format:
{
    "country": "<country name or null if not identifiable>",
    "fields": ["<field1>", "<field2>", ...]
}

Available fields you can identify:
- "population" — number of people
- "capital" — capital city
- "currency" — money/currency used
- "languages" — languages spoken
- "region" — geographic region
- "subregion" — geographic subregion
- "borders" — neighboring/bordering countries
- "area" — land area/size
- "timezones" — time zones
- "flag" — country flag
- "official_name" — official country name
- "calling_code" — phone/calling code
- "continent" — continent
- "independent" — independence status
- "landlocked" — whether landlocked
- "car_side" — driving side
- "demonym" — what citizens are called
- "gini" — income inequality index
- "tld" — top-level domain
- "maps" — map links

Rules:
- If the user asks a general question like "Tell me about X" or "What do you know about X", return ALL common fields: ["population", "capital", "currency", "languages", "region", "continent", "area", "flag"]
- If no country is found in the query, set "country" to null
- Always normalize country names (e.g., "US" -> "United States", "UK" -> "United Kingdom")
- If the user asks about multiple things, include all relevant fields
- Return ONLY the JSON, no other text"""


async def identify_intent(state: AgentState) -> dict:
    """Extract the country name and requested fields from the user's query.

    Uses an LLM to parse the natural language query into structured data.

    Args:
        state: The current agent state containing the user's query.

    Returns:
        Dict with updated state fields: country, requested_fields, and possibly error.
    """
    query = state["query"]
    logger.info(f"Identifying intent for query: {query}")

    settings = get_settings()

    try:
        llm = ChatGoogleGenerativeAI(
            model=settings.MODEL_NAME,
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=0,
        )

        messages = [
            SystemMessage(content=INTENT_SYSTEM_PROMPT),
            HumanMessage(content=query),
        ]

        response = await llm.ainvoke(messages)
        response_text = response.content.strip()

        if response_text.startswith("```"):
            lines = response_text.split("\n")
            response_text = "\n".join(
                line for line in lines if not line.strip().startswith("```")
            )

        parsed = json.loads(response_text)
        country = parsed.get("country")
        fields = parsed.get("fields", [])

        if not country:
            logger.warning(f"No country identified in query: {query}")
            return {
                "country": None,
                "requested_fields": [],
                "error": "I couldn't identify a country in your question. Please ask about a specific country, for example: 'What is the population of Germany?'",
            }

        logger.info(f"Intent identified — country: {country}, fields: {fields}")
        return {
            "country": country,
            "requested_fields": fields,
            "error": None,
        }

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse LLM response as JSON: {e}")
        return {
            "country": None,
            "requested_fields": [],
            "error": "I had trouble understanding your question. Could you rephrase it?",
        }
    except Exception as e:
        logger.error(f"Intent identification failed: {e}")
        return {
            "country": None,
            "requested_fields": [],
            "error": f"An error occurred while processing your question: {str(e)}",
        }
