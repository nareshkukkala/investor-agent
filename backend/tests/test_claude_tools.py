# backend/tests/test_claude_tools.py
import pytest
from unittest.mock import MagicMock, AsyncMock, patch


def make_tool_use_block(tool_id, name, input_data):
    block = MagicMock()
    block.type = "tool_use"
    block.id = tool_id
    block.name = name
    block.input = input_data
    block.model_dump = MagicMock(return_value={
        "type": "tool_use",
        "id": tool_id,
        "name": name,
        "input": input_data,
    })
    return block


def make_text_block(text):
    block = MagicMock()
    block.type = "text"
    block.text = text
    block.model_dump = MagicMock(return_value={"type": "text", "text": text})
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


@pytest.mark.asyncio
async def test_tool_error_yields_text_not_exception():
    """When execute_tool raises, Claude should still get a response (via is_error tool_result)."""
    tool_block = make_tool_use_block(
        "tu_err", "get_fred_series",
        {"series_id": "BADID", "series_name": "Bad Series"},
    )
    mock_create_response = MagicMock()
    mock_create_response.stop_reason = "tool_use"
    mock_create_response.content = [tool_block]
    # The tool_block needs model_dump() to work
    tool_block.model_dump = MagicMock(return_value={
        "type": "tool_use", "id": "tu_err", "name": "get_fred_series",
        "input": {"series_id": "BADID", "series_name": "Bad Series"},
    })

    mock_stream = make_stream(["I could not retrieve that data."])

    with patch("agents.claude.anthropic_client.messages.create", return_value=mock_create_response):
        with patch("agents.claude.anthropic_client.messages.stream", return_value=mock_stream):
            with patch("agents.claude.execute_tool", new_callable=AsyncMock) as mock_exec:
                mock_exec.side_effect = ValueError("FRED API key invalid or missing")
                from agents.claude import stream_agent_response_with_tools
                events = []
                async for event in stream_agent_response_with_tools(
                    system_prompt="You are a financial analyst.",
                    messages=[{"role": "user", "content": "What is the rate?"}],
                    tools=[{"name": "get_fred_series"}],
                ):
                    events.append(event)

    text_events = [e for e in events if e["type"] == "text"]
    assert len(text_events) > 0
    assert "".join(e["text"] for e in text_events) == "I could not retrieve that data."
