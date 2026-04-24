# backend/tools/fetchers.py
import httpx
from config import settings

FRED_BASE_URL = "https://api.stlouisfed.org/fred/series/observations"


async def fetch_fred_series(series_id: str, limit: int = 3) -> dict:
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                FRED_BASE_URL,
                params={
                    "series_id": series_id,
                    "api_key": settings.fred_api_key,
                    "file_type": "json",
                    "sort_order": "desc",
                    "limit": limit * 3,  # fetch extra to account for "." missing values
                },
            )
            if response.status_code == 403:
                raise ValueError("FRED API key invalid or missing")
            if response.status_code == 400:
                raise ValueError(f"FRED API error for series '{series_id}': {response.text}")
            response.raise_for_status()
            data = response.json()
            observations = [
                {"date": obs["date"], "value": obs["value"]}
                for obs in data.get("observations", [])
                if obs["value"] != "."
            ]
            return {
                "series_id": series_id,
                "observations": observations[:limit],
            }
    except (ValueError, RuntimeError):
        raise
    except httpx.TimeoutException:
        raise RuntimeError(f"FRED API timed out fetching '{series_id}'")
    except httpx.HTTPError as exc:
        raise RuntimeError(f"FRED API network error for '{series_id}': {exc}")
