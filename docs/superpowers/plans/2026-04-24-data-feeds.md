# Data Feed Integration — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a `get_fred_series` tool to 6 investor agents so Claude can fetch live FRED economic data (mortgage rates, CPI, rent indices, India macro) mid-conversation via the Anthropic tool use API.

**Architecture:** A new `backend/tools/` module defines tool schemas, fetches from the FRED API, and executes tool calls. `stream_agent_response_with_tools` in `claude.py` runs a two-step agentic loop: non-streaming call to detect tool use → execute fetchers concurrently → streaming call with tool results. The chat router routes the 6 data agents through this new path; the 4 writing agents stay on the existing path unchanged.

**Tech Stack:** Python `httpx` (already installed via requirements), Anthropic SDK tool use API, React `useState` for `toolStatus`, SSE `{"tool": "..."}` event type.

---

## File Map

```
backend/
├── tools/
│   ├── __init__.py              CREATE — empty package marker
│   ├── definitions.py           CREATE — FRED_TOOL_SCHEMA + AGENT_TOOLS dict
│   ├── fetchers.py              CREATE — fetch_fred_series(series_id, limit) → dict
│   └── executor.py              CREATE — execute_tool(name, input) → JSON string
├── agents/
│   └── claude.py                MODIFY — add stream_agent_response_with_tools()
├── routers/
│   └── chat.py                  MODIFY — route data agents to tools-enabled path
├── config.py                    MODIFY — add fred_api_key: str = ""
└── tests/
    ├── test_tools.py             CREATE — fetcher + executor unit tests
    └── test_claude_tools.py      CREATE — agentic loop integration tests

frontend/src/
├── api/chat.ts                  MODIFY — add tool?: string to streamChatFetch return type
├── hooks/useSSE.ts              MODIFY — add toolStatus state + handle chunk.tool
└── components/ChatAgent.tsx     MODIFY — render ⚡ tool status indicator
```

---

## Task 1: Config + Tool Definitions

**Files:**
- Modify: `backend/config.py`
- Create: `backend/tools/__init__.py`
- Create: `backend/tools/definitions.py`
- Test: `backend/tests/test_tools.py` (partial — definitions only)

- [ ] **Step 1: Write the failing test**

Create `backend/tests/test_tools.py`:

```python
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

def test_all_ten_agents_present():
    assert len(AGENT_TOOLS) == 10
```

- [ ] **Step 2: Run to verify failure**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/backend"
python3 -m pytest tests/test_tools.py::test_data_agents_have_fred_tool -v
```

Expected: `ModuleNotFoundError: No module named 'tools'`

- [ ] **Step 3: Add `fred_api_key` to `backend/config.py`**

Add one line to the `Settings` class (after `skills_dir`):

```python
fred_api_key: str = ""
```

Full updated `backend/config.py`:

```python
# backend/config.py
from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    database_url: str
    test_database_url: str = ""
    anthropic_api_key: str
    google_client_id: str
    google_client_secret: str
    jwt_secret: str
    frontend_url: str = "http://localhost:5173"
    backend_url: str = "http://localhost:8000"
    cookie_secure: bool = False
    skills_dir: str = "../skills"
    fred_api_key: str = ""

    model_config = {"env_file": ".env"}

settings = Settings()

SKILLS_PATH = Path(__file__).parent / settings.skills_dir
if not SKILLS_PATH.exists():
    raise ValueError(f"SKILLS_PATH does not exist: {SKILLS_PATH}. Check SKILLS_DIR in .env")
```

- [ ] **Step 4: Create `backend/tools/__init__.py`**

```python
# backend/tools/__init__.py
```

- [ ] **Step 5: Create `backend/tools/definitions.py`**

```python
# backend/tools/definitions.py

FRED_TOOL_SCHEMA = {
    "name": "get_fred_series",
    "description": (
        "Fetch the latest values for a FRED economic data series. "
        "Use this to get current mortgage rates, CPI, interest rates, rent indices, "
        "housing price indices, and other economic indicators for US and India markets. "
        "Key US series: MORTGAGE30US (30yr mortgage), FEDFUNDS (fed funds rate), "
        "CPIAUCSL (US CPI), RRVRUSQ156N (rental vacancy), CSUSHPINSA (Case-Shiller HPI). "
        "Key India series: INDCPIALLMINMEI (India CPI), INTDSRINM193N (India lending rate), "
        "INDIRLTLT01STM (India long-term rates)."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "series_id": {
                "type": "string",
                "description": "FRED series ID, e.g. MORTGAGE30US, CPIAUCSL, FEDFUNDS, INDCPIALLMINMEI",
            },
            "series_name": {
                "type": "string",
                "description": "Human-readable name shown to the user while fetching, e.g. '30-year mortgage rate'",
            },
            "limit": {
                "type": "integer",
                "description": "Number of most recent observations to return (default 3)",
                "default": 3,
            },
        },
        "required": ["series_id", "series_name"],
    },
}

DATA_AGENTS = {
    "market-analyst",
    "financial-analyst",
    "feasibility-analyst",
    "deal-sourcer",
    "asset-manager",
    "tax-1031-watchdog",
}

_ALL_SLUGS = [
    "deal-sourcer",
    "market-analyst",
    "financial-analyst",
    "feasibility-analyst",
    "deal-memo-writer",
    "asset-manager",
    "strategy-ops",
    "lp-communications",
    "acquisitions-coordinator",
    "tax-1031-watchdog",
]

AGENT_TOOLS: dict[str, list[dict]] = {
    slug: [FRED_TOOL_SCHEMA] if slug in DATA_AGENTS else []
    for slug in _ALL_SLUGS
}
```

- [ ] **Step 6: Run tests**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/backend"
python3 -m pytest tests/test_tools.py -v
```

Expected:
```
PASSED tests/test_tools.py::test_data_agents_have_fred_tool
PASSED tests/test_tools.py::test_non_data_agents_have_no_tools
PASSED tests/test_tools.py::test_fred_tool_schema_has_required_fields
PASSED tests/test_tools.py::test_all_ten_agents_present
```

- [ ] **Step 7: Commit**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
git add backend/config.py backend/tools/ backend/tests/test_tools.py
git commit -m "feat: add FRED tool definitions and fred_api_key config"
```

---

## Task 2: FRED Fetcher

**Files:**
- Create: `backend/tools/fetchers.py`
- Modify: `backend/tests/test_tools.py` (add fetcher tests)

- [ ] **Step 1: Add fetcher tests to `backend/tests/test_tools.py`**

Append to the existing file:

```python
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
```

- [ ] **Step 2: Run to verify failure**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/backend"
python3 -m pytest tests/test_tools.py::test_fetch_fred_series_returns_observations -v
```

Expected: `ImportError: cannot import name 'fetch_fred_series' from 'tools.fetchers'`

- [ ] **Step 3: Create `backend/tools/fetchers.py`**

```python
# backend/tools/fetchers.py
import httpx
from config import settings

FRED_BASE_URL = "https://api.stlouisfed.org/fred/series/observations"


async def fetch_fred_series(series_id: str, limit: int = 3) -> dict:
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(
            FRED_BASE_URL,
            params={
                "series_id": series_id,
                "api_key": settings.fred_api_key,
                "file_type": "json",
                "sort_order": "desc",
                "limit": limit + 5,  # fetch extra to account for "." missing values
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
```

- [ ] **Step 4: Run fetcher tests**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/backend"
python3 -m pytest tests/test_tools.py -v
```

Expected: 8 tests PASSED (4 from Task 1 + 4 new fetcher tests).

- [ ] **Step 5: Commit**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
git add backend/tools/fetchers.py backend/tests/test_tools.py
git commit -m "feat: add FRED fetcher with httpx"
```

---

## Task 3: Tool Executor

**Files:**
- Create: `backend/tools/executor.py`
- Modify: `backend/tests/test_tools.py` (add executor tests)

- [ ] **Step 1: Add executor tests to `backend/tests/test_tools.py`**

Append to the existing file:

```python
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
```

- [ ] **Step 2: Run to verify failure**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/backend"
python3 -m pytest tests/test_tools.py::test_executor_dispatches_get_fred_series -v
```

Expected: `ImportError: cannot import name 'execute_tool' from 'tools.executor'`

- [ ] **Step 3: Create `backend/tools/executor.py`**

```python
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
```

- [ ] **Step 4: Run all tool tests**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/backend"
python3 -m pytest tests/test_tools.py -v
```

Expected: 11 tests PASSED.

- [ ] **Step 5: Commit**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
git add backend/tools/executor.py backend/tests/test_tools.py
git commit -m "feat: add tool executor dispatching get_fred_series"
```

---

## Task 4: Agentic Loop in claude.py

**Files:**
- Modify: `backend/agents/claude.py`
- Create: `backend/tests/test_claude_tools.py`

- [ ] **Step 1: Write `backend/tests/test_claude_tools.py`**

```python
# backend/tests/test_claude_tools.py
import pytest
from unittest.mock import MagicMock, AsyncMock, patch


def make_tool_use_block(tool_id, name, input_data):
    block = MagicMock()
    block.type = "tool_use"
    block.id = tool_id
    block.name = name
    block.input = input_data
    return block


def make_text_block(text):
    block = MagicMock()
    block.type = "text"
    block.text = text
    return block


def make_stream(tokens):
    stream = MagicMock()
    stream.__enter__ = MagicMock(return_value=stream)
    stream.__exit__ = MagicMock(return_value=False)
    stream.text_stream = iter(tokens)
    return stream


@pytest.mark.asyncio
async def test_tool_use_loop_yields_tool_event_then_text():
    tool_block = make_tool_use_block(
        "tu_123", "get_fred_series",
        {"series_id": "MORTGAGE30US", "series_name": "30yr Mortgage Rate"},
    )
    mock_create_response = MagicMock()
    mock_create_response.stop_reason = "tool_use"
    mock_create_response.content = [tool_block]

    mock_stream = make_stream(["Current rate is ", "6.85%."])

    with patch("agents.claude.anthropic_client.messages.create", return_value=mock_create_response):
        with patch("agents.claude.anthropic_client.messages.stream", return_value=mock_stream):
            with patch("agents.claude.execute_tool", new_callable=AsyncMock) as mock_exec:
                mock_exec.return_value = '{"series_id": "MORTGAGE30US", "observations": [{"date": "2025-01-01", "value": "6.85"}]}'
                from agents.claude import stream_agent_response_with_tools
                events = []
                async for event in stream_agent_response_with_tools(
                    system_prompt="You are a financial analyst.",
                    messages=[{"role": "user", "content": "What is the mortgage rate?"}],
                    tools=[{"name": "get_fred_series"}],
                ):
                    events.append(event)

    tool_events = [e for e in events if e["type"] == "tool"]
    text_events = [e for e in events if e["type"] == "text"]

    assert len(tool_events) == 1
    assert "30yr Mortgage Rate" in tool_events[0]["name"]
    assert tool_events[0] == events[0]  # tool event comes first
    assert "".join(e["text"] for e in text_events) == "Current rate is 6.85%."


@pytest.mark.asyncio
async def test_no_tool_use_yields_text_directly():
    text_block = make_text_block("Rates are currently high.")
    mock_create_response = MagicMock()
    mock_create_response.stop_reason = "end_turn"
    mock_create_response.content = [text_block]

    with patch("agents.claude.anthropic_client.messages.create", return_value=mock_create_response):
        from agents.claude import stream_agent_response_with_tools
        events = []
        async for event in stream_agent_response_with_tools(
            system_prompt="You are a financial analyst.",
            messages=[{"role": "user", "content": "Hello"}],
            tools=[{"name": "get_fred_series"}],
        ):
            events.append(event)

    assert len(events) == 1
    assert events[0]["type"] == "text"
    assert events[0]["text"] == "Rates are currently high."


@pytest.mark.asyncio
async def test_multiple_tool_calls_execute_concurrently():
    block1 = make_tool_use_block("tu_1", "get_fred_series", {"series_id": "MORTGAGE30US", "series_name": "Mortgage"})
    block2 = make_tool_use_block("tu_2", "get_fred_series", {"series_id": "CPIAUCSL", "series_name": "CPI"})

    mock_create_response = MagicMock()
    mock_create_response.stop_reason = "tool_use"
    mock_create_response.content = [block1, block2]

    mock_stream = make_stream(["Done."])

    with patch("agents.claude.anthropic_client.messages.create", return_value=mock_create_response):
        with patch("agents.claude.anthropic_client.messages.stream", return_value=mock_stream):
            with patch("agents.claude.execute_tool", new_callable=AsyncMock) as mock_exec:
                mock_exec.return_value = '{"series_id": "X", "observations": []}'
                from agents.claude import stream_agent_response_with_tools
                events = []
                async for event in stream_agent_response_with_tools(
                    system_prompt="sys",
                    messages=[{"role": "user", "content": "hi"}],
                    tools=[],
                ):
                    events.append(event)

    tool_events = [e for e in events if e["type"] == "tool"]
    assert len(tool_events) == 2
    assert mock_exec.call_count == 2
```

- [ ] **Step 2: Run to verify failure**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/backend"
python3 -m pytest tests/test_claude_tools.py::test_tool_use_loop_yields_tool_event_then_text -v
```

Expected: `ImportError: cannot import name 'stream_agent_response_with_tools' from 'agents.claude'`

- [ ] **Step 3: Update `backend/agents/claude.py`**

Add the new function below the existing `stream_agent_response`. Full file:

```python
# backend/agents/claude.py
from typing import AsyncGenerator
import asyncio
import anthropic
from config import settings
from tools.executor import execute_tool

anthropic_client = anthropic.Anthropic(api_key=settings.anthropic_api_key)


async def stream_agent_response(
    system_prompt: str,
    messages: list[dict],
    model: str = "claude-opus-4-7",
    max_tokens: int = 4096,
) -> AsyncGenerator[str, None]:
    # SDK stream() is synchronous — blocks the event loop per request.
    # For concurrent load, wrap in asyncio.to_thread.
    with anthropic_client.messages.stream(
        model=model,
        max_tokens=max_tokens,
        system=system_prompt,
        messages=messages,
    ) as stream:
        for text in stream.text_stream:
            yield text


async def stream_agent_response_with_tools(
    system_prompt: str,
    messages: list[dict],
    tools: list[dict],
    model: str = "claude-opus-4-7",
    max_tokens: int = 4096,
) -> AsyncGenerator[dict, None]:
    # Yields {"type": "tool", "name": "..."} or {"type": "text", "text": "..."}

    # Step 1: non-streaming call — Claude may request tool use
    response = anthropic_client.messages.create(
        model=model,
        max_tokens=max_tokens,
        system=system_prompt,
        messages=messages,
        tools=tools,
    )

    if response.stop_reason == "tool_use":
        tool_use_blocks = [b for b in response.content if b.type == "tool_use"]

        # Yield a status event for each tool call
        for block in tool_use_blocks:
            name = block.input.get("series_name", block.input.get("series_id", "data"))
            yield {"type": "tool", "name": f"Fetching FRED {name}…"}

        # Execute all tool calls concurrently
        tool_results = await asyncio.gather(*[
            execute_tool(block.name, block.input)
            for block in tool_use_blocks
        ])

        # Build updated messages with assistant response + tool results
        updated_messages = messages + [
            {"role": "assistant", "content": response.content},
            {
                "role": "user",
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result,
                    }
                    for block, result in zip(tool_use_blocks, tool_results)
                ],
            },
        ]

        # Step 3: stream final response with tool results incorporated
        with anthropic_client.messages.stream(
            model=model,
            max_tokens=max_tokens,
            system=system_prompt,
            messages=updated_messages,
            tools=tools,
        ) as stream:
            for text in stream.text_stream:
                yield {"type": "text", "text": text}

    else:
        # Claude chose not to use tools — yield text blocks directly
        for block in response.content:
            if hasattr(block, "text"):
                yield {"type": "text", "text": block.text}
```

- [ ] **Step 4: Run agentic loop tests**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/backend"
python3 -m pytest tests/test_claude_tools.py -v
```

Expected: 3 tests PASSED.

- [ ] **Step 5: Run all backend tests to verify no regressions**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/backend"
python3 -m pytest tests/ -v
```

Expected: all tests PASSED (20 existing + 3 new = 23 total).

- [ ] **Step 6: Commit**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
git add backend/agents/claude.py backend/tests/test_claude_tools.py
git commit -m "feat: add agentic tool-use loop to claude.py"
```

---

## Task 5: Update Chat Router

**Files:**
- Modify: `backend/routers/chat.py`

No new tests needed — the existing `test_chat.py` tests cover the non-tools path. The router change is transparent to those tests because `AGENT_TOOLS["deal-sourcer"]` is non-empty, but the test mocks `stream_agent_response` directly. We verify the change by running the full suite.

- [ ] **Step 1: Update `backend/routers/chat.py`**

Replace the full file:

```python
# backend/routers/chat.py
import json
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from dependencies import get_db, get_current_user
from models import User, Conversation, Message
from schemas import ConversationOut, MessageOut
from agents.loader import load_skill, AGENT_SKILLS
from agents.claude import stream_agent_response, stream_agent_response_with_tools
from tools.definitions import AGENT_TOOLS

router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    message: str
    conversation_id: UUID | None = None


def _get_or_create_conversation(
    db: Session, user: User, agent_name: str, first_message: str, conversation_id: UUID | None
) -> Conversation:
    if conversation_id:
        conv = db.get(Conversation, conversation_id)
        if not conv or conv.user_id != user.id:
            raise HTTPException(status_code=404, detail="Conversation not found")
        return conv
    title = first_message[:60] + ("..." if len(first_message) > 60 else "")
    conv = Conversation(user_id=user.id, agent_name=agent_name, title=title)
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv


@router.post("/{agent_name}")
def chat(
    agent_name: str,
    body: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if agent_name not in AGENT_SKILLS:
        raise HTTPException(status_code=422, detail=f"Unknown agent: {agent_name}")

    system_prompt = load_skill(agent_name)
    conv = _get_or_create_conversation(db, current_user, agent_name, body.message, body.conversation_id)

    user_msg = Message(conversation_id=conv.id, role="user", content=body.message)
    db.add(user_msg)
    db.commit()

    history = db.query(Message).filter_by(conversation_id=conv.id).order_by(Message.created_at).all()
    messages = [{"role": m.role, "content": m.content} for m in history[-20:]]
    tools = AGENT_TOOLS.get(agent_name, [])

    async def event_stream():
        full_response: list[str] = []
        yield f"data: {json.dumps({'conversation_id': str(conv.id)})}\n\n"

        if tools:
            async for event in stream_agent_response_with_tools(
                system_prompt=system_prompt,
                messages=messages,
                tools=tools,
            ):
                if event["type"] == "tool":
                    yield f"data: {json.dumps({'tool': event['name']})}\n\n"
                elif event["type"] == "text":
                    full_response.append(event["text"])
                    yield f"data: {json.dumps({'text': event['text']})}\n\n"
        else:
            async for chunk in stream_agent_response(
                system_prompt=system_prompt,
                messages=messages,
            ):
                full_response.append(chunk)
                yield f"data: {json.dumps({'text': chunk})}\n\n"

        yield "data: [DONE]\n\n"
        assistant_msg = Message(
            conversation_id=conv.id,
            role="assistant",
            content="".join(full_response),
        )
        db.add(assistant_msg)
        db.commit()

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.get("/{agent_name}/conversations", response_model=list[ConversationOut])
def list_conversations(
    agent_name: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Conversation)
        .filter_by(user_id=current_user.id, agent_name=agent_name)
        .order_by(Conversation.created_at.desc())
        .all()
    )


@router.get("/conversations/{conversation_id}/messages", response_model=list[MessageOut])
def get_messages(
    conversation_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    conv = db.get(Conversation, conversation_id)
    if not conv or conv.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conv.messages
```

- [ ] **Step 2: Run full test suite**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/backend"
python3 -m pytest tests/ -v
```

Expected: all 23 tests PASSED. The existing `test_chat.py` tests use `patch("routers.chat.stream_agent_response")` which still works because the non-tools path calls it directly.

- [ ] **Step 3: Commit**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
git add backend/routers/chat.py
git commit -m "feat: route data agents through tool-use path in chat router"
```

---

## Task 6: Frontend — SSE Tool Status

**Files:**
- Modify: `frontend/src/api/chat.ts`
- Modify: `frontend/src/hooks/useSSE.ts`
- Modify: `frontend/src/components/ChatAgent.tsx`

- [ ] **Step 1: Update `frontend/src/api/chat.ts` — add `tool` to return type**

Change line 15 only — update the generator's return type:

```typescript
): AsyncGenerator<{ text?: string; conversation_id?: string; tool?: string }> {
```

Full updated `frontend/src/api/chat.ts`:

```typescript
import { apiJson } from './client'
import type { Conversation, Message } from '../types'

export const listConversations = (agentSlug: string) =>
  apiJson<Conversation[]>(`/chat/${agentSlug}/conversations`)

export const getMessages = (conversationId: string) =>
  apiJson<Message[]>(`/chat/conversations/${conversationId}/messages`)

export async function* streamChatFetch(
  agentSlug: string,
  message: string,
  conversationId?: string,
  signal?: AbortSignal,
): AsyncGenerator<{ text?: string; conversation_id?: string; tool?: string }> {
  const res = await fetch(`/chat/${agentSlug}`, {
    method: 'POST',
    credentials: 'include',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, conversation_id: conversationId ?? null }),
    signal,
  })
  if (!res.ok) throw new Error(`Chat failed: ${res.status}`)
  const reader = res.body!.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop() ?? ''
    for (const line of lines) {
      if (line.startsWith('data: ') && line !== 'data: [DONE]') {
        yield JSON.parse(line.slice(6))
      }
    }
  }
}
```

- [ ] **Step 2: Update `frontend/src/hooks/useSSE.ts` — add `toolStatus`**

```typescript
import { useState, useCallback, useRef, useEffect } from 'react'
import { streamChatFetch } from '../api/chat'

export function useChatStream(agentSlug: string) {
  const [streaming, setStreaming] = useState(false)
  const [streamingText, setStreamingText] = useState('')
  const [toolStatus, setToolStatus] = useState('')
  const abortRef = useRef<AbortController | null>(null)

  useEffect(() => {
    return () => { abortRef.current?.abort() }
  }, [])

  const sendMessage = useCallback(async (
    message: string,
    conversationId: string | undefined,
    onConversationId: (id: string) => void,
    onComplete: (fullText: string) => void,
  ) => {
    abortRef.current?.abort()
    const controller = new AbortController()
    abortRef.current = controller

    setStreaming(true)
    setStreamingText('')
    setToolStatus('')
    let full = ''
    try {
      for await (const chunk of streamChatFetch(agentSlug, message, conversationId, controller.signal)) {
        if (chunk.conversation_id) onConversationId(chunk.conversation_id)
        if (chunk.tool) setToolStatus(chunk.tool)
        if (chunk.text) {
          setToolStatus('')
          full += chunk.text
          setStreamingText(full)
        }
      }
      onComplete(full)
    } catch (err) {
      if (err instanceof Error && err.name === 'AbortError') return
      throw err
    } finally {
      setStreaming(false)
      setStreamingText('')
      setToolStatus('')
    }
  }, [agentSlug])

  return { streaming, streamingText, toolStatus, sendMessage }
}
```

- [ ] **Step 3: Update `frontend/src/components/ChatAgent.tsx` — render tool indicator**

Change line 15 to destructure `toolStatus`:

```tsx
const { streaming, streamingText, toolStatus, sendMessage } = useChatStream(agent.slug)
```

Add the tool status indicator just before the `{streaming && ...}` block in the messages list. Find this section in ChatAgent.tsx:

```tsx
          {streaming && (
            <div className="flex justify-start">
              <StreamingMessage text={streamingText} />
            </div>
          )}
```

Replace it with:

```tsx
          {toolStatus && (
            <div className="flex justify-start">
              <div className="text-slate-500 text-xs px-2 py-1">⚡ {toolStatus}</div>
            </div>
          )}
          {streaming && streamingText && (
            <div className="flex justify-start">
              <StreamingMessage text={streamingText} />
            </div>
          )}
```

- [ ] **Step 4: Verify TypeScript compiles**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/frontend"
npx tsc --noEmit
```

Expected: no errors.

- [ ] **Step 5: Commit**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
git add frontend/src/api/chat.ts frontend/src/hooks/useSSE.ts frontend/src/components/ChatAgent.tsx
git commit -m "feat: add tool status SSE event and ⚡ indicator in chat UI"
```

---

## Running the Complete App

```bash
# Terminal 1 — Backend
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/backend"
/Library/Frameworks/Python.framework/Versions/3.10/bin/python3 -m uvicorn main:app --reload --port 8000

# Terminal 2 — Frontend
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/frontend"
npm run dev
```

Open `http://localhost:5173`, navigate to **Market Analyst** or **Financial Analyst**, and ask *"What is the current 30-year mortgage rate?"* — you should see `⚡ Fetching FRED 30yr Mortgage Rate…` briefly before Claude's response.

**Required in `backend/.env`:**
```
FRED_API_KEY=<your key from fred.stlouisfed.org>   # already added
```
