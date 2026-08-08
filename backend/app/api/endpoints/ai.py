from typing import Any, Optional
import asyncio
import json
import time
import logging

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from langchain_core.messages import HumanMessage
import openai

from app.core.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)

AGENT_TIMEOUT_SECONDS = 120

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = "default_session"

async def stream_generator(payload: ChatRequest):
    t0 = time.perf_counter()
    
    if not settings.OPENAI_API_KEY:
        yield f"data: {json.dumps({'error': True, 'error_code': 'MISSING_API_KEY', 'message': 'No API Key configured.'})}\n\n"
        return

    try:
        from app.agents.graph import app as agent_graph
        config = {"configurable": {"thread_id": payload.session_id}}
        
        first_time = None

        async for event in agent_graph.astream_events(
            {"messages": [HumanMessage(content=payload.message)]},
            config=config,
            version="v1",
        ):
            kind = event["event"]
            if kind == "on_chat_model_stream" and event.get("name") == "final_llm":
                if not first_time:
                    first_time = time.perf_counter()
                    logger.info(f"NVIDIA_TTFT: {first_time - t0:.3f}s")

                chunk = event["data"]["chunk"]
                if hasattr(chunk, 'content') and chunk.content:
                    yield f"data: {json.dumps({'chunk': chunk.content})}\n\n"

        t_end = time.perf_counter()
        logger.info(f"NVIDIA_TOTAL: {t_end - t0:.3f}s")
        yield f"data: {json.dumps({'done': True})}\n\n"

    except asyncio.TimeoutError:
        logger.error(f"NVIDIA_TIMEOUT after {time.perf_counter() - t0:.3f}s")
        yield f"data: {json.dumps({'error': True, 'error_code': 'NVIDIA_TIMEOUT', 'message': 'The AI inference service took too long to respond.', 'retryable': True})}\n\n"
    except openai.AuthenticationError:
        yield f"data: {json.dumps({'error': True, 'error_code': 'INVALID_API_KEY', 'message': 'Invalid API Key.'})}\n\n"
    except openai.RateLimitError:
        yield f"data: {json.dumps({'error': True, 'error_code': 'RATE_LIMIT', 'message': 'Rate limit exceeded. Please try again later.', 'retryable': True})}\n\n"
    except openai.APIConnectionError:
        yield f"data: {json.dumps({'error': True, 'error_code': 'CONNECTION_ERROR', 'message': 'Network error communicating with the AI provider.', 'retryable': True})}\n\n"
    except openai.APIError as e:
        yield f"data: {json.dumps({'error': True, 'error_code': 'API_ERROR', 'message': f'AI API returned an error: {str(e)}'})}\n\n"
    except Exception as e:
        yield f"data: {json.dumps({'error': True, 'error_code': 'INTERNAL_ERROR', 'message': f'Sorry, I ran into an internal error: {str(e)}'})}\n\n"


@router.post("/chat")
async def chat(payload: ChatRequest):
    """
    Routes a user message through the LangGraph agent and streams the response via SSE.
    """
    return StreamingResponse(stream_generator(payload), media_type="text/event-stream")

