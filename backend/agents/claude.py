# backend/agents/claude.py
from typing import AsyncGenerator
import anthropic
from config import settings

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
