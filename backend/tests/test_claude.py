# backend/tests/test_claude.py
import pytest
from unittest.mock import patch, MagicMock
from agents.claude import stream_agent_response

def make_mock_stream(tokens):
    mock = MagicMock()
    mock.__enter__ = MagicMock(return_value=mock)
    mock.__exit__ = MagicMock(return_value=False)
    mock.text_stream = iter(tokens)
    return mock

@pytest.mark.asyncio
async def test_stream_agent_response_yields_text():
    mock_stream = make_mock_stream(["Hello", " world", "!"])
    with patch("agents.claude.anthropic_client.messages.stream", return_value=mock_stream):
        chunks = []
        async for chunk in stream_agent_response(
            system_prompt="You are a test agent.",
            messages=[{"role": "user", "content": "hi"}],
        ):
            chunks.append(chunk)
    assert "".join(chunks) == "Hello world!"

@pytest.mark.asyncio
async def test_stream_agent_response_empty_messages():
    mock_stream = make_mock_stream(["ok"])
    with patch("agents.claude.anthropic_client.messages.stream", return_value=mock_stream):
        chunks = [c async for c in stream_agent_response(system_prompt="s", messages=[])]
    assert chunks == ["ok"]
