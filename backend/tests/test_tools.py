# backend/tests/test_tools.py
from tools.definitions import AGENT_TOOLS, DATA_AGENTS

def test_data_agents_have_fred_tool():
    for slug in DATA_AGENTS:
        assert len(AGENT_TOOLS[slug]) == 1
        assert AGENT_TOOLS[slug][0]["name"] == "get_fred_series"

def test_non_data_agents_have_no_tools():
    for slug in ["deal-memo-writer", "strategy-ops", "lp-communications", "acquisitions-coordinator"]:
        assert AGENT_TOOLS[slug] == []

def test_fred_tool_schema_has_required_fields():
    schema = AGENT_TOOLS["market-analyst"][0]
    assert schema["name"] == "get_fred_series"
    assert "series_id" in schema["input_schema"]["properties"]
    assert "series_name" in schema["input_schema"]["properties"]
    assert schema["input_schema"]["required"] == ["series_id", "series_name"]

def test_all_agents_match_known_slugs():
    from agents.loader import AGENT_SKILLS
    assert set(AGENT_TOOLS.keys()) == set(AGENT_SKILLS.keys())

import pytest
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.mark.asyncio
async def test_fetch_fred_series_returns_observations():
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = {
        "observations": [
            {"date": "2025-01-01", "value": "6.85"},
            {"date": "2024-12-01", "value": "6.72"},
            {"date": "2024-11-01", "value": "6.60"},
        ]
    }

    mock_client = AsyncMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=False)
    mock_client.get = AsyncMock(return_value=mock_response)

    with patch("tools.fetchers.httpx.AsyncClient", return_value=mock_client):
        from tools.fetchers import fetch_fred_series
        result = await fetch_fred_series("MORTGAGE30US", limit=3)

    assert result["series_id"] == "MORTGAGE30US"
    assert len(result["observations"]) == 3
    assert result["observations"][0]["value"] == "6.85"
    assert result["observations"][0]["date"] == "2025-01-01"


@pytest.mark.asyncio
async def test_fetch_fred_series_skips_missing_values():
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = {
        "observations": [
            {"date": "2025-01-01", "value": "."},
            {"date": "2024-12-01", "value": "6.72"},
        ]
    }

    mock_client = AsyncMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=False)
    mock_client.get = AsyncMock(return_value=mock_response)

    with patch("tools.fetchers.httpx.AsyncClient", return_value=mock_client):
        from tools.fetchers import fetch_fred_series
        result = await fetch_fred_series("MORTGAGE30US", limit=3)

    assert len(result["observations"]) == 1
    assert result["observations"][0]["value"] == "6.72"


@pytest.mark.asyncio
async def test_fetch_fred_series_invalid_key_raises():
    mock_response = MagicMock()
    mock_response.status_code = 403
    mock_response.text = "Bad API key"

    mock_client = AsyncMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=False)
    mock_client.get = AsyncMock(return_value=mock_response)

    with patch("tools.fetchers.httpx.AsyncClient", return_value=mock_client):
        from tools.fetchers import fetch_fred_series
        with pytest.raises(ValueError, match="invalid or missing"):
            await fetch_fred_series("MORTGAGE30US")


@pytest.mark.asyncio
async def test_fetch_fred_series_bad_series_raises():
    mock_response = MagicMock()
    mock_response.status_code = 400
    mock_response.text = "Series does not exist"

    mock_client = AsyncMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=False)
    mock_client.get = AsyncMock(return_value=mock_response)

    with patch("tools.fetchers.httpx.AsyncClient", return_value=mock_client):
        from tools.fetchers import fetch_fred_series
        with pytest.raises(ValueError, match="FRED API error"):
            await fetch_fred_series("BADSERIESID")


@pytest.mark.asyncio
async def test_executor_dispatches_get_fred_series():
    with patch("tools.executor.fetch_fred_series", new_callable=AsyncMock) as mock_fetch:
        mock_fetch.return_value = {
            "series_id": "MORTGAGE30US",
            "observations": [{"date": "2025-01-01", "value": "6.85"}],
        }
        from tools.executor import execute_tool
        result = await execute_tool(
            "get_fred_series",
            {"series_id": "MORTGAGE30US", "series_name": "30yr Mortgage Rate"},
        )

    import json
    parsed = json.loads(result)
    assert parsed["series_id"] == "MORTGAGE30US"
    assert parsed["observations"][0]["value"] == "6.85"
    mock_fetch.assert_called_once_with("MORTGAGE30US", limit=3)


@pytest.mark.asyncio
async def test_executor_passes_custom_limit():
    with patch("tools.executor.fetch_fred_series", new_callable=AsyncMock) as mock_fetch:
        mock_fetch.return_value = {"series_id": "CPIAUCSL", "observations": []}
        from tools.executor import execute_tool
        await execute_tool(
            "get_fred_series",
            {"series_id": "CPIAUCSL", "series_name": "US CPI", "limit": 5},
        )
    mock_fetch.assert_called_once_with("CPIAUCSL", limit=5)


@pytest.mark.asyncio
async def test_executor_unknown_tool_raises():
    from tools.executor import execute_tool
    with pytest.raises(ValueError, match="Unknown tool"):
        await execute_tool("get_nonexistent_tool", {})
