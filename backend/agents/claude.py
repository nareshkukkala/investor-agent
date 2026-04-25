# backend/agents/claude.py
from typing import AsyncGenerator
import asyncio
import anthropic
from config import settings
from tools.executor import execute_tool

_anthropic_client: anthropic.Anthropic | None = None


def _get_client() -> anthropic.Anthropic:
    global _anthropic_client
    if _anthropic_client is None:
        _anthropic_client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    return _anthropic_client


async def stream_agent_response(
    system_prompt: str,
    messages: list[dict],
    model: str = "claude-opus-4-7",
    max_tokens: int = 4096,
) -> AsyncGenerator[str, None]:
    # SDK stream() is synchronous — blocks the event loop per request.
    # For concurrent load, wrap in asyncio.to_thread.
    with _get_client().messages.stream(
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
    response = _get_client().messages.create(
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

        # Execute all tool calls concurrently; capture errors instead of raising
        raw_results = await asyncio.gather(
            *[execute_tool(block.name, block.input) for block in tool_use_blocks],
            return_exceptions=True,
        )

        # Build tool_result content, marking failures with is_error
        tool_result_content = []
        for block, result in zip(tool_use_blocks, raw_results):
            if isinstance(result, Exception):
                tool_result_content.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": f"Error fetching data: {result}",
                    "is_error": True,
                })
            else:
                tool_result_content.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result,
                })

        # Build updated messages with assistant response + tool results
        # Convert SDK ContentBlock objects to dicts for serialization safety
        updated_messages = messages + [
            {"role": "assistant", "content": [b.model_dump() for b in response.content]},
            {"role": "user", "content": tool_result_content},
        ]

        # Step 3: stream final response with tool results incorporated
        with _get_client().messages.stream(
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
