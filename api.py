
from __future__ import annotations

import logging
import time
import uuid
from typing import Any, Dict

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from .processor import TextStreamProcessor

logger = logging.getLogger("text_service")
logging.basicConfig(level=logging.INFO)

app = FastAPI(title="Text Processing Service", version="1.0.0")
processor = TextStreamProcessor()


@app.middleware("http")
async def add_request_id_and_log(request: Request, call_next):
    request_id = str(uuid.uuid4())
    start = time.time()
    try:
        response = await call_next(request)
    except Exception:
        logger.exception("Unhandled exception", extra={"request_id": request_id})
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error", "request_id": request_id},
        )
    duration = time.time() - start
    logger.info(
        "Request handled",
        extra={
            "request_id": request_id,
            "path": request.url.path,
            "method": request.method,
            "status_code": response.status_code,
            "duration_ms": int(duration * 1000),
        },
    )
    response.headers["X-Request-ID"] = request_id
    return response


@app.post("/streams")
async def create_stream() -> Dict[str, Any]:
    stream_id = processor.create_stream()
    return {"stream_id": stream_id}


@app.delete("/streams/{stream_id}")
async def delete_stream(stream_id: str) -> Dict[str, Any]:
    processor.delete_stream(stream_id)
    return {"status": "deleted"}


@app.post("/streams/{stream_id}/chunks")
async def add_chunk(stream_id: str, body: Dict[str, Any]) -> Dict[str, Any]:
    text = body.get("text")
    priority = body.get("priority", "normal")
    if not isinstance(text, str) or not text:
        raise HTTPException(status_code=400, detail="Field 'text' is required and must be non-empty")

    accepted, message = processor.add_chunk(stream_id, text, priority)
    if not accepted:
        raise HTTPException(status_code=429, detail=message)

    return {"status": "ok", "message": message}


@app.get("/streams/{stream_id}/stats")
async def get_stats(stream_id: str) -> Dict[str, Any]:
    stats = processor.get_stats(stream_id)
    if stats is None:
        raise HTTPException(status_code=404, detail="Stream not found")

    return {
        "stream_id": stream_id,
        "word_count": stats.word_count,
        "unique_words": len(stats.unique_words),
        "avg_word_length": stats.avg_word_length,
        "flags": [
            {
                "rule_name": f.rule_name,
                "message": f.message,
                "confidence": f.confidence,
                "span": f.span,
            }
            for f in stats.flags
        ],
    }


@app.get("/health")
async def health() -> Dict[str, Any]:
    return {"status": "ok"}
