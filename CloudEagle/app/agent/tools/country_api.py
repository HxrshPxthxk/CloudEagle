"""REST Countries API client with retry logic and field extraction."""

from __future__ import annotations

import httpx
import logging
import asyncio
from typing import Optional, List, Dict
from app.config import get_settings

logger = logging.getLogger(__name__)

# Mapping from user-friendly field names to extraction logic
FIELD_MAPPING = {
    "population": "population",
    "capital": "capital",
    "currency": "currencies",
    "currencies": "currencies",
    "language": "languages",
    "languages": "languages",
    "region": "region",
    "subregion": "subregion",
    "borders": "borders",
    "area": "area",
    "timezones": "timezones",
    "timezone": "timezones",
    "flag": "flags",
    "flags": "flags",
    "official_name": "name",
    "name": "name",
    "calling_code": "idd",
    "phone_code": "idd",
    "continent": "continents",
    "continents": "continents",
    "maps": "maps",
    "coat_of_arms": "coatOfArms",
    "tld": "tld",
    "independent": "independent",
    "landlocked": "landlocked",
    "car_side": "car",
    "demonym": "demonyms",
    "gini": "gini",
    "start_of_week": "startOfWeek",
}


async def fetch_country(country_name: str) -> Optional[dict]:
    """Fetch country data from the REST Countries API.

    Args:
        country_name: The name of the country to look up.

    Returns:
        The first matching country data dict, or None if not found.

    Raises:
        httpx.HTTPError: If the request fails after retries.
    """
    settings = get_settings()
    url = f"{settings.REST_COUNTRIES_BASE_URL}/name/{country_name}"

    last_error = None
    for attempt in range(settings.HTTP_MAX_RETRIES + 1):
        try:
            async with httpx.AsyncClient(timeout=settings.HTTP_TIMEOUT) as client:
                response = await client.get(url)

                if response.status_code == 404:
                    logger.warning(f"Country not found: {country_name}")
                    return None

                response.raise_for_status()
                data = response.json()

                if isinstance(data, list) and len(data) > 0:
                    logger.info(
                        f"Successfully fetched data for: {country_name} "
                        f"(matched: {data[0].get('name', {}).get('common', 'unknown')})"
                    )
                    return data[0]

                return None

        except (httpx.TimeoutException, httpx.ConnectError) as e:
            last_error = e
            if attempt < settings.HTTP_MAX_RETRIES:
                wait_time = 2**attempt
                logger.warning(
                    f"Attempt {attempt + 1} failed for {country_name}: {e}. "
                    f"Retrying in {wait_time}s..."
                )
                await asyncio.sleep(wait_time)
            else:
                logger.error(
                    f"All {settings.HTTP_MAX_RETRIES + 1} attempts failed "
                    f"for {country_name}: {e}"
                )

    raise last_error if last_error else Exception("Unknown error fetching country data")


def extract_fields(raw_data: dict, fields: List[str]) -> Dict[str, object]:
    """Extract and format requested fields from raw API response.

    Args:
        raw_data: The raw country data from the API.
        fields: List of user-friendly field names to extract.

    Returns:
        A dict of field_name -> formatted value.
    """
    result: Dict[str, object] = {}

    for field in fields:
        field_lower = field.lower().strip()
        api_key = FIELD_MAPPING.get(field_lower)

        if not api_key or api_key not in raw_data:
            # Try direct key access as fallback
            if field_lower in raw_data:
                result[field] = raw_data[field_lower]
            continue

        value = raw_data[api_key]

        # Format specific fields for readability
        if field_lower in ("currency", "currencies") and isinstance(value, dict):
            formatted = []
            for code, info in value.items():
                name = info.get("name", code)
                symbol = info.get("symbol", "")
                formatted.append(f"{name} ({code}) {symbol}".strip())
            result[field] = ", ".join(formatted)

        elif field_lower in ("language", "languages") and isinstance(value, dict):
            result[field] = ", ".join(value.values())

        elif field_lower == "capital" and isinstance(value, list):
            result[field] = ", ".join(value)

        elif field_lower in ("official_name", "name") and isinstance(value, dict):
            result[field] = {
                "common": value.get("common", ""),
                "official": value.get("official", ""),
            }

        elif field_lower in ("flag", "flags") and isinstance(value, dict):
            result[field] = value.get("png", value.get("svg", ""))

        elif field_lower in ("calling_code", "phone_code") and isinstance(value, dict):
            root = value.get("root", "")
            suffixes = value.get("suffixes", [])
            if suffixes:
                result[field] = f"{root}{suffixes[0]}"
            else:
                result[field] = root

        elif field_lower in ("continent", "continents") and isinstance(value, list):
            result[field] = ", ".join(value)

        elif field_lower in ("timezone", "timezones") and isinstance(value, list):
            result[field] = ", ".join(value)

        elif field_lower == "borders" and isinstance(value, list):
            result[field] = ", ".join(value) if value else "No bordering countries"

        elif field_lower == "area":
            result[field] = f"{value:,.0f} km²" if isinstance(value, (int, float)) else str(value)

        elif field_lower == "population":
            result[field] = f"{value:,}" if isinstance(value, (int, float)) else str(value)

        elif field_lower == "demonym" and isinstance(value, dict):
            eng = value.get("eng", {})
            result[field] = eng.get("m", str(value))

        elif field_lower == "gini" and isinstance(value, dict):
            latest = max(value.keys()) if value else None
            result[field] = f"{value[latest]} ({latest})" if latest else "N/A"

        else:
            result[field] = value

    return result
