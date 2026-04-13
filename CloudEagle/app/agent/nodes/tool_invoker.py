
import logging
from app.agent.state import AgentState
from app.agent.tools.country_api import fetch_country, extract_fields

logger = logging.getLogger(__name__)


async def invoke_tool(state: AgentState) -> dict:
    """Fetch country data from the REST Countries API and extract requested fields.

    Skips the API call if an error was already set by a previous node.

    Args:
        state: The current agent state with country and requested_fields.

    Returns:
        Dict with updated state fields: api_data and possibly error.
    """
    # Skip if there's already an error (e.g., no country identified)
    if state.get("error"):
        logger.info("Skipping tool invocation due to existing error.")
        return {"api_data": None}

    country = state.get("country")
    fields = state.get("requested_fields", [])

    if not country:
        return {
            "api_data": None,
            "error": "No country was identified to look up.",
        }

    logger.info(f"Invoking REST Countries API for: {country}")

    try:
        raw_data = await fetch_country(country)

        if raw_data is None:
            logger.warning(f"Country not found in API: {country}")
            return {
                "api_data": None,
                "error": f"I couldn't find a country named '{country}'. Please check the spelling and try again.",
            }

        # Extract only the requested fields
        if fields:
            extracted = extract_fields(raw_data, fields)
        else:
            # If no specific fields requested, extract common ones
            default_fields = [
                "population", "capital", "currency", "languages",
                "region", "continent", "area", "flag",
            ]
            extracted = extract_fields(raw_data, default_fields)

        # Add the actual country name from the API for accuracy
        actual_name = raw_data.get("name", {}).get("common", country)
        extracted["_country_name"] = actual_name

        logger.info(f"Extracted data for {actual_name}: {extracted}")
        return {
            "api_data": extracted,
            "error": None,
        }

    except Exception as e:
        logger.error(f"API call failed for {country}: {e}")
        return {
            "api_data": None,
            "error": f"I'm having trouble reaching the country data service right now. Please try again in a moment.",
        }
