# Data Feed Integration — Design Spec

**Date:** 2026-04-24
**Status:** Approved

---

## Overview

Upgrade the 6 data-sensitive AI agents to pull live market data from FRED (Federal Reserve Economic Data) during conversations. Claude uses tool use (function calling) to decide when to fetch data, executes the fetch mid-stream, and incorporates results into its response. The other 4 writing agents are unchanged.

---

## Scope

**In scope (v1):**
- FRED API integration via `get_fred_series` tool
- 6 agents: Market Analyst, Financial Analyst, Feasibility Analyst, Deal Sourcer, Asset Manager, Tax/1031 Watchdog
- US + India macro data (FRED carries India series)
- `⚡ Fetching…` status indicator in chat UI

**Out of scope (v1):**
- BLS employment data
- Census ACS demographics
- RBI (authenticated, no public API)
- PropEquity, MagicBricks, Housing.com, CoStar, RealPage (paywalled)
- Form agent (`/analyze`) tool use — chat only for now

---

## Architecture

### Agentic Loop

```
User message
  → Claude API call with tools=[get_fred_series]
  → stop_reason == "tool_use": execute fetcher(s) concurrently
  → yield SSE: {"tool": "Fetching FRED <series_name>…"}
  → Claude API call with tool_results (streaming)
  → yield SSE: {"text": "..."} chunks as normal
```

The existing `stream_agent_response` function is unchanged and used by the 4 non-tool agents. A new `stream_agent_response_with_tools` handles the agentic loop.

### FRED Series Reference

Key series IDs Claude can request:

| Series ID | Description | Market |
|---|---|---|
| `MORTGAGE30US` | 30-year fixed mortgage rate | US |
| `FEDFUNDS` | Federal funds effective rate | US |
| `CPIAUCSL` | CPI all items (inflation) | US |
| `RRVRUSQ156N` | Rental vacancy rate | US |
| `CSUSHPINSA` | Case-Shiller home price index | US |
| `MORTGAGE15US` | 15-year fixed mortgage rate | US |
| `USSTHPI` | FHFA house price index | US |
| `INDCPIALLMINMEI` | India CPI | India |
| `INTDSRINM193N` | India lending rate | India |
| `INDIRLTLT01STM` | India long-term interest rates | India |

---

## File Map

```
backend/
├── tools/
│   ├── __init__.py
│   ├── definitions.py     # Tool schemas per agent slug
│   ├── fetchers.py        # httpx calls to FRED API
│   └── executor.py        # tool_name → fetcher dispatcher
├── agents/
│   └── claude.py          # Add stream_agent_response_with_tools()
├── routers/
│   └── chat.py            # Route tool-enabled agents to new function
├── config.py              # Add fred_api_key field
├── .env                   # FRED_API_KEY already added
└── tests/
    ├── test_tools.py
    └── test_claude_tools.py

frontend/src/
├── hooks/useSSE.ts        # Add toolStatus state
└── components/ChatAgent.tsx  # Render ⚡ status indicator
```

---

## Backend Design

### `backend/tools/definitions.py`

Exports `AGENT_TOOLS: dict[str, list[dict]]` — maps agent slug to tool schema list. The 6 data agents get `[FRED_TOOL_SCHEMA]`. The other 4 map to `[]`.

```python
FRED_TOOL_SCHEMA = {
    "name": "get_fred_series",
    "description": "Fetch the latest values for a FRED economic data series. Use this to get current mortgage rates, CPI, interest rates, rent indices, housing price indices, and other economic indicators for US and India markets.",
    "input_schema": {
        "type": "object",
        "properties": {
            "series_id": {
                "type": "string",
                "description": "FRED series ID, e.g. MORTGAGE30US, CPIAUCSL, FEDFUNDS, INDCPIALLMINMEI"
            },
            "series_name": {
                "type": "string",
                "description": "Human-readable name for this series, shown to the user while fetching"
            },
            "limit": {
                "type": "integer",
                "description": "Number of most recent observations to return (default 3)",
                "default": 3
            }
        },
        "required": ["series_id", "series_name"]
    }
}

DATA_AGENTS = {
    "market-analyst", "financial-analyst", "feasibility-analyst",
    "deal-sourcer", "asset-manager", "tax-1031-watchdog"
}

AGENT_TOOLS = {slug: [FRED_TOOL_SCHEMA] if slug in DATA_AGENTS else [] for slug in [
    "deal-sourcer", "market-analyst", "financial-analyst", "feasibility-analyst",
    "deal-memo-writer", "asset-manager", "strategy-ops", "lp-communications",
    "acquisitions-coordinator", "tax-1031-watchdog"
]}
```

### `backend/tools/fetchers.py`

```python
async def fetch_fred_series(series_id: str, limit: int = 3) -> dict:
    # GET https://api.stlouisfed.org/fred/series/observations
    # Returns: {"series_id": ..., "observations": [{"date": ..., "value": ...}]}
```

Uses `httpx.AsyncClient`. Returns a clean dict with the latest `limit` observations. Raises `ValueError` with a clear message if the series is not found or the API key is invalid.

### `backend/tools/executor.py`

```python
async def execute_tool(tool_name: str, tool_input: dict) -> str:
    # Dispatches to fetcher, returns JSON string for tool_result content
```

Maps `"get_fred_series"` → `fetch_fred_series`. Returns a JSON string. Unknown tool names raise `ValueError`.

### `backend/agents/claude.py` — new function

```python
async def stream_agent_response_with_tools(
    system_prompt: str,
    messages: list[dict],
    tools: list[dict],
    model: str = "claude-opus-4-7",
    max_tokens: int = 4096,
) -> AsyncGenerator[dict, None]:
    # Yields dicts: {"type": "tool", "name": "..."} or {"type": "text", "text": "..."}
    # Step 1: non-streaming call with tools to detect tool_use
    # Step 2: if tool_use blocks, execute concurrently, yield tool events
    # Step 3: streaming call with tool_results, yield text events
```

Yields structured dicts (not raw strings) so routers can differentiate tool events from text.

### `backend/routers/chat.py`

The `event_stream()` generator checks `AGENT_TOOLS[agent_name]`:
- Non-empty → calls `stream_agent_response_with_tools`, emits `data: {"tool": "..."}` events before text
- Empty → calls existing `stream_agent_response`, emits `data: {"text": "..."}` as before

### `backend/config.py`

```python
fred_api_key: str = ""
```

---

## Frontend Design

### `frontend/src/hooks/useSSE.ts`

Add `toolStatus: string` to the hook return. Set from `chunk.tool` events, cleared when first `chunk.text` arrives.

### `frontend/src/components/ChatAgent.tsx`

While `toolStatus` is non-empty, render above the streaming bubble:

```
⚡ Fetching FRED mortgage rate…
```

Plain `text-slate-500 text-xs` styling. Disappears immediately when text starts.

---

## Testing

### `backend/tests/test_tools.py`
- `test_fetch_fred_series_returns_observations` — mock httpx, verify response shape
- `test_fetch_fred_series_invalid_key_raises` — mock 400 response
- `test_executor_dispatches_get_fred_series`
- `test_executor_unknown_tool_raises`

### `backend/tests/test_claude_tools.py`
- `test_tool_use_loop_executes_and_streams_text` — mock Anthropic, verify tool→result→stream flow
- `test_no_tools_uses_original_path` — verify non-data agents skip tool path
- `test_tool_status_event_yielded` — verify `{"type": "tool", ...}` event appears before text

---

## Environment Variables

```
FRED_API_KEY=   # already added — free at fred.stlouisfed.org/docs/api/api_key.html
```

BLS_API_KEY and CENSUS_API_KEY reserved for v2 but not required now.

---

## Out of Scope (v2)

- BLS employment data (`get_bls_employment`)
- Census ACS demographics (`get_census_acs`)
- Form agent (`/analyze`) tool use
- RBI rates (authenticated only)
- Paid sources: CoStar, RealPage, PropEquity, MagicBricks, Housing.com
