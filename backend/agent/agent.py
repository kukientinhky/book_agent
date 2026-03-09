"""
Core AI Agent for the Book Education Information Agent.
Uses Pydantic AI framework with MCP (Model Context Protocol) tool integration
for multi-turn conversation with context awareness, guardrails enforcement,
and RAG-powered responses.

Architecture:
  Pydantic AI Agent  ──(MCPServerStdio)──►  MCP Server (mcp_tools/server.py)
       │                                        │
       │                                   7 MCP Tools:
       │                                     search_books, get_book_details,
       │                                     recommend_books, search_by_genre,
       │                                     search_by_author, get_author_details,
       │                                     summarize_book
       │
       ├── Guardrails (pre-check)
       ├── Conversation History (SQLite)
    └── Observability (Langfuse + metrics)
"""
import json
import uuid
import sys
import os
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional

import config
from agent.prompts import SYSTEM_PROMPT
from agent.db_utils import (
    save_message, get_conversation_history, create_session,
)
from agent.models import ChatRequest, ToolCall
from guardrails.guardrails import (
    check_guardrails, sanitize_input, get_friendly_error_message,
)

from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServerStdio
from pydantic_ai.messages import (
    ModelMessage, ModelRequest, ModelResponse,
    UserPromptPart, TextPart,
)
from langfuse import Langfuse

# Initialize Langfuse client
langfuse = Langfuse()

logger = logging.getLogger(__name__)

# =============================================================================
# Path to the MCP server module — runs as a subprocess managed by Pydantic AI
_project_root = Path(__file__).resolve().parent.parent

mcp_server = MCPServerStdio(
    sys.executable,
    args=["-m", "mcp_tools.server"],
    env=os.environ.copy(),
    cwd=str(_project_root),
    timeout=30,
)

# =============================================================================
# Pydantic AI Agent — BookWise AI (uses MCP tools)
# =============================================================================

book_agent = Agent(
    model=config.get_pydantic_ai_model(),
    system_prompt=SYSTEM_PROMPT,
    toolsets=[mcp_server],
    retries=2,
)


def _normalize_tool_args(raw_args: Any) -> Dict[str, Any]:
    """Convert tool args into a JSON-serializable mapping for API responses and traces."""
    if raw_args is None:
        return {}
    if isinstance(raw_args, dict):
        return raw_args
    if hasattr(raw_args, "model_dump"):
        return raw_args.model_dump()
    if hasattr(raw_args, "dict"):
        return raw_args.dict()
    if isinstance(raw_args, str):
        try:
            parsed = json.loads(raw_args)
            return parsed if isinstance(parsed, dict) else {"value": parsed}
        except json.JSONDecodeError:
            return {"value": raw_args}
    return {"value": str(raw_args)}


def _extract_sources_from_tool_payload(content_str: str) -> List[Dict[str, Any]]:
    """Best-effort extraction of source metadata from MCP tool outputs."""
    sources: list[Dict[str, Any]] = []
    try:
        parsed = json.loads(content_str)
    except (json.JSONDecodeError, TypeError):
        return sources

    if isinstance(parsed, list):
        for item in parsed:
            if isinstance(item, dict) and "metadata" in item and isinstance(item["metadata"], dict):
                sources.append(item["metadata"])
    elif isinstance(parsed, dict) and isinstance(parsed.get("books"), list):
        for book in parsed["books"]:
            if isinstance(book, dict):
                sources.append(book)

    return sources


def _extract_tool_events(messages: List[ModelMessage]) -> List[Dict[str, Any]]:
    """Collect tool call metadata from Pydantic AI messages in execution order."""
    tool_events: list[Dict[str, Any]] = []
    tool_round = 0

    for message in messages:
        if isinstance(message, ModelResponse):
            for part in message.parts:
                if type(part).__name__ == "ToolCallPart":
                    tool_round += 1
                    tool_events.append(
                        {
                            "round": tool_round,
                            "tool_name": getattr(part, "tool_name", "unknown_tool"),
                            "args": _normalize_tool_args(getattr(part, "args", None)),
                            "result_summary": None,
                            "raw_payload": None,
                            "status": "requested",
                        }
                    )

        if isinstance(message, ModelRequest):
            for part in message.parts:
                if type(part).__name__ != "ToolReturnPart":
                    continue

                tool_name = getattr(part, "tool_name", "unknown_tool")
                content_str = str(getattr(part, "content", "") or "")
                matching_event = next(
                    (
                        event
                        for event in reversed(tool_events)
                        if event["tool_name"] == tool_name and event["status"] != "completed"
                    ),
                    None,
                )

                if matching_event is None:
                    tool_round += 1
                    matching_event = {
                        "round": tool_round,
                        "tool_name": tool_name,
                        "args": {},
                        "result_summary": None,
                        "raw_payload": None,
                        "status": "requested",
                    }
                    tool_events.append(matching_event)

                matching_event["raw_payload"] = content_str
                matching_event["result_summary"] = content_str[:200]
                matching_event["status"] = "completed"

    return tool_events


def _record_tool_observations(parent_observation: Any, tool_events: List[Dict[str, Any]]) -> None:
    """Create explicit Langfuse child observations for completed tool calls."""
    for event in tool_events:
        if event.get("status") != "completed":
            continue

        try:
            tool_observation = parent_observation.start_observation(
                name=event["tool_name"],
                as_type="tool",
                input={
                    "args": event.get("args", {}),
                    "round": event.get("round"),
                },
                metadata={
                    "status": event.get("status"),
                    "payload_length": len(event.get("raw_payload") or ""),
                    "raw_payload_preview": (event.get("raw_payload") or "")[:2000],
                },
            )
            tool_observation.update(
                output=event.get("result_summary"),
                metadata={
                    "status": event.get("status"),
                    "payload_length": len(event.get("raw_payload") or ""),
                    "raw_payload_preview": (event.get("raw_payload") or "")[:2000],
                },
            )
            tool_observation.end()
        except Exception as exc:
            logger.warning(f"Failed to record Langfuse tool observation for {event.get('tool_name')}: {exc}")


# =============================================================================
# Streaming Chat Function (SSE)
# =============================================================================

async def chat_stream(request: ChatRequest):
    """
    Stream chat response as Server-Sent Events (SSE).
    Yields SSE-formatted strings: event:token, event:sources, event:tools, event:done, event:error.
    """
    session_id = request.session_id or str(uuid.uuid4())
    request_id = str(uuid.uuid4())
    stream_start = __import__('time').time()
    user_message = sanitize_input(request.message)
    root_observation = langfuse.start_observation(
        name="BookWise_Stream",
        as_type="agent",
        input={
            "message": user_message,
            "session_id": session_id,
            "user_id": request.user_id or "anonymous",
            "search_type": (
                request.search_type.value
                if hasattr(request.search_type, "value")
                else str(request.search_type)
            ),
        },
        metadata={"request_id": request_id},
    )
    root_observation.update_trace(
        user_id=request.user_id or "anonymous",
        session_id=session_id,
        input={"message": user_message},
        metadata={
            "request_id": request_id,
            "search_type": (
                request.search_type.value
                if hasattr(request.search_type, "value")
                else str(request.search_type)
            ),
        },
    )

    # 2. Check guardrails
    guardrail_result = await check_guardrails(user_message)
    if not guardrail_result:
        rejection_msg = get_friendly_error_message(guardrail_result)
        await save_message(session_id, "user", user_message)
        await save_message(session_id, "assistant", rejection_msg)
        yield f"event: token\ndata: {json.dumps({'text': rejection_msg})}\n\n"
        yield f"event: done\ndata: {json.dumps({'session_id': session_id, 'guardrail_triggered': True})}\n\n"
        # Track guardrail rejection in Langfuse
        try:
            root_observation.update(
                output={"message": rejection_msg},
                metadata={
                    "guardrail_reason": guardrail_result.reason,
                    "guardrail_category": guardrail_result.category,
                    "guardrail_triggered": True,
                },
            )
            root_observation.update_trace(
                session_id=session_id,
                user_id=request.user_id or "anonymous",
                tags=["stream", "guardrail_blocked"],
                metadata={
                    "guardrail_reason": guardrail_result.reason,
                    "guardrail_category": guardrail_result.category,
                    "input_length": len(user_message),
                }
            )
        except Exception:
            pass
        try:
            root_observation.end()
            langfuse.flush()
        except Exception:
            pass
        return

    # 3. Build conversation context
    await create_session(session_id, request.user_id)
    history = await get_conversation_history(session_id, limit=10)

    message_history: list[ModelMessage] = []
    for msg in history:
        if msg["role"] == "user":
            message_history.append(
                ModelRequest(parts=[UserPromptPart(content=msg["content"])])
            )
        elif msg["role"] == "assistant":
            message_history.append(
                ModelResponse(parts=[TextPart(content=msg["content"])])
            )

    # Yield session_id immediately so frontend knows what session we're in
    yield f"event: session\ndata: {json.dumps({'session_id': session_id})}\n\n"

    # Emit a "thinking" status so frontend can show processing indicator
    yield f"event: status\ndata: {json.dumps({'status': 'thinking', 'message': '🧠 Analyzing your question...'})}\n\n"

    # 4. Stream response from Pydantic AI agent
    full_response = ""
    tools_used = []
    sources = []
    tool_events: list[Dict[str, Any]] = []
    trace_tags = ["stream", "chat"]
    trace_metadata: dict[str, Any] = {"request_id": request_id}
    should_emit_error = False
    error_payload: Optional[str] = None

    try:
        async with book_agent.run_stream(
            user_message,
            message_history=message_history,
        ) as result:
            # ── Tool calls have ALREADY happened by this point ──
            # Inspect all_messages() to find tool calls and emit them as SSE events
            try:
                tool_events = _extract_tool_events(result.all_messages())
                for event in tool_events:
                    if event.get("status") != "completed":
                        continue

                    tools_used.append(event["tool_name"])
                    yield f"event: tool_call\ndata: {json.dumps({'tool': event['tool_name'], 'round': event['round'], 'status': 'completed'})}\n\n"
                    sources.extend(_extract_sources_from_tool_payload(event.get("raw_payload") or ""))

                _record_tool_observations(root_observation, tool_events)
            except Exception as e:
                logger.warning(f"Failed to extract tool usage info in stream: {e}")

            # Emit status: now generating response
            if tools_used:
                yield f"event: status\ndata: {json.dumps({'status': 'generating', 'message': '✍️ Generating response...'})}\n\n"

            # ── Now stream the text tokens ──
            async for text in result.stream_text(delta=True):
                full_response += text
                yield f"event: token\ndata: {json.dumps({'text': text})}\n\n"

            # Deduplicate sources
            seen_sources = {}
            deduped = []
            for source in sources:
                book_id = source.get("id") or source.get("book_id")
                book_title = source.get("title", "").strip().lower()
                key = f"id_{book_id}" if book_id else (f"title_{book_title}" if book_title else None)
                if key and key not in seen_sources:
                    seen_sources[key] = True
                    deduped.append(source)

            if tools_used:
                yield f"event: tools\ndata: {json.dumps({'tools_used': tools_used})}\n\n"
            if deduped:
                yield f"event: sources\ndata: {json.dumps({'sources': deduped[:5]})}\n\n"

            # ── Langfuse: Track token usage, latency, tool calls, cost ──
            try:
                latency_ms = round((__import__('time').time() - stream_start) * 1000, 2)

                # Extract token usage from result
                usage_data = None
                if hasattr(result, 'usage'):
                    try:
                        usage_info = result.usage()
                        usage_data = {
                            "input": usage_info.request_tokens or 0,
                            "output": usage_info.response_tokens or 0,
                            "total": (usage_info.request_tokens or 0) + (usage_info.response_tokens or 0),
                        }
                    except Exception:
                        pass

                # Estimate cost (GPT-4o-mini pricing: $0.15/1M input, $0.60/1M output)
                cost_usd = None
                if usage_data:
                    cost_usd = round(
                        (usage_data["input"] * 0.15 / 1_000_000) +
                        (usage_data["output"] * 0.60 / 1_000_000),
                        6
                    )

                trace_metadata.update(
                    {
                        "input_length": len(user_message),
                        "output_length": len(full_response),
                        "tools_used": tools_used,
                        "tool_rounds": len(tool_events),
                        "sources_count": len(deduped),
                        "latency_ms": latency_ms,
                        "cost_usd": cost_usd,
                    }
                )
                if tools_used:
                    trace_tags.append("tool_use")

                root_observation.update(
                    output={"message": full_response},
                    metadata=trace_metadata,
                )
                root_observation.update_trace(
                    session_id=session_id,
                    user_id=request.user_id or "anonymous",
                    tags=trace_tags,
                    metadata=trace_metadata,
                    output={"message": full_response},
                )

                generation = root_observation.start_observation(
                    name="llm_call",
                    as_type="generation",
                    model=config.LLM_MODEL,
                    input=user_message,
                    metadata={
                        "tools_used": tools_used,
                        "tool_count": len(tools_used),
                        "latency_ms": latency_ms,
                        "cost_usd": cost_usd,
                        "sources_count": len(deduped),
                    },
                )
                generation.update(
                    output=full_response,
                    usage_details={
                        "input": usage_data["input"] if usage_data else 0,
                        "output": usage_data["output"] if usage_data else 0,
                        "total": usage_data["total"] if usage_data else 0,
                    } if usage_data else None,
                    cost_details={"total": cost_usd} if cost_usd is not None else None,
                )
                generation.end()

                logger.info(
                    f"[Langfuse] Tracked stream: session={session_id}, "
                    f"tools={tools_used}, tokens={usage_data}, "
                    f"cost=${cost_usd}, latency={latency_ms}ms"
                )
            except Exception as e:
                logger.warning(f"Langfuse stream tracking issue: {e}")

    except Exception as e:
        teardown_error = "Attempted to exit cancel scope in a different task than it was entered in"
        if full_response and teardown_error in str(e):
            logger.warning(f"Suppressing stream teardown error after successful response: {e}")
        else:
            logger.error(f"Stream error: {e}")
            should_emit_error = True
            error_payload = str(e)
            error_msg = "I'm sorry, I'm having trouble connecting. Please try again later."
            if not full_response:
                full_response = error_msg
                yield f"event: token\ndata: {json.dumps({'text': error_msg})}\n\n"
            yield f"event: error\ndata: {json.dumps({'error': str(e)})}\n\n"
            trace_tags = ["stream", "error"]
            trace_metadata.update(
                {
                    "error": str(e),
                    "latency_ms": round((__import__('time').time() - stream_start) * 1000, 2),
                    "tools_used": tools_used,
                    "tool_rounds": len(tool_events),
                }
            )

    # 5. Save messages to DB
    await save_message(session_id, "user", user_message)
    await save_message(session_id, "assistant", full_response or "No response generated.")

    try:
        root_observation.update(
            output={"message": full_response or "No response generated."},
            metadata=trace_metadata,
        )
        root_observation.update_trace(
            user_id=request.user_id or "anonymous",
            session_id=session_id,
            tags=trace_tags,
            metadata=trace_metadata,
            output={"message": full_response or "No response generated."},
        )
        if should_emit_error and error_payload:
            root_observation.update(level="ERROR", status_message=error_payload)
        root_observation.end()
        langfuse.flush()
    except Exception:
        pass

    yield f"event: done\ndata: {json.dumps({'session_id': session_id})}\n\n"

