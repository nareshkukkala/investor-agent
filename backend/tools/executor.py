# backend/tools/executor.py
import json
from tools.fetchers import fetch_fred_series


async def execute_tool(tool_name: str, tool_input: dict) -> str:
    if tool_name == "get_fred_series":
        series_id = tool_input["series_id"]
        limit = tool_input.get("limit", 3)
        result = await fetch_fred_series(series_id, limit=limit)
        return json.dumps(result)
    raise ValueError(f"Unknown tool: {tool_name}")
