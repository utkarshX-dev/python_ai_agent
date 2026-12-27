import os
import threading
from contextlib import asynccontextmanager
from uuid import UUID

from fastapi import FastAPI, HTTPException
from openai import APIConnectionError
from pydantic import BaseModel, Field

import assistant_service


@asynccontextmanager
async def lifespan(app):
    assistant_service.start_tools()
    yield
    assistant_service.stop_tools()


app = FastAPI(title="Local AI Assistant API", lifespan=lifespan)

_sessions = {}
_session_locks = {}
_sessions_lock = threading.Lock()


class ChatRequest(BaseModel):
    session_id: UUID
    message: str = Field(min_length=1, max_length=4000)


def _lock_for_session(session_id):
    with _sessions_lock:
        return _session_locks.setdefault(session_id, threading.Lock())


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "model": os.getenv("OPENAI_MODEL") or "not configured",
    }


@app.post("/api/chat")
def chat(request: ChatRequest):
    message = request.message.strip()
    if not message:
        raise HTTPException(status_code=422, detail="Message cannot be blank.")

    session_id = str(request.session_id)
    with _lock_for_session(session_id):
        history = _sessions.setdefault(session_id, [])
        try:
            answer = assistant_service.generate_response(history, message)
        except APIConnectionError as error:
            raise HTTPException(
                status_code=503,
                detail=(
                    "Could not connect to the configured model endpoint. "
                    "Check that your local model server is running."
                ),
            ) from error
        history.extend([
            {"role": "user", "content": message},
            {"role": "assistant", "content": answer},
        ])

    return {"answer": answer}


@app.delete("/api/chat/{session_id}")
def clear_chat(session_id: UUID):
    session_key = str(session_id)
    with _lock_for_session(session_key):
        _sessions.pop(session_key, None)
    return {"status": "cleared"}
