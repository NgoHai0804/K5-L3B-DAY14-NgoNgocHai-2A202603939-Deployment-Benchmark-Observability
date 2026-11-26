"""
Production AI Agent — Part 6 Final Project.

Chạy: uvicorn app.main:app --workers 2
Kiểm tra: python check_production_ready.py
"""
import json
import logging
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import Depends, FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from app.auth import verify_api_key
from app.config import settings
from app.cost_guard import check_budget, record_cost
from app.rate_limiter import check_rate_limit
from app.redis_client import redis_healthy
from utils.mock_llm import ask as llm_ask


# ── Structured JSON logging (tiêu chí 10) ────────────────────────────
class JsonFormatter(logging.Formatter):
    def format(self, record):
        payload = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for key, value in getattr(record, "extra_fields", {}).items():
            payload[key] = value
        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
logging.basicConfig(level=logging.INFO, handlers=[handler])
logger = logging.getLogger("agent")


# ── Lifespan: log startup/shutdown (tiêu chí 11) ─────────────────────
# uvicorn tự bắt SIGTERM -> gọi shutdown lifecycle -> chờ request in-flight.
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(json.dumps({"event": "startup", "environment": settings.environment}))
    yield
    logger.info(json.dumps({"event": "shutdown"}))


app = FastAPI(title="Production AI Agent", lifespan=lifespan)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Mỗi request ghi 1 dòng log JSON hợp lệ."""
    start = time.perf_counter()
    response = await call_next(request)
    logger.info(json.dumps({
        "event": "request",
        "method": request.method,
        "path": request.url.path,
        "status": response.status_code,
        "ms": round((time.perf_counter() - start) * 1000, 1),
    }, ensure_ascii=False))
    return response


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    user_id: str | None = None


# ── Health / Readiness (tiêu chí 4, 5) ───────────────────────────────
@app.get("/health")
def health():
    """Liveness: luôn 200 khi process còn chạy (kể cả khi Redis chưa kết nối)."""
    return {"status": "ok"}


@app.get("/ready")
def ready():
    """Readiness: 200 khi sẵn sàng; 503 khi Redis không kết nối được."""
    if not redis_healthy():
        raise HTTPException(status_code=503, detail="Redis not ready")
    return {"status": "ready"}


# ── /ask: auth -> rate limit -> budget -> LLM -> record cost ─────────
@app.post("/ask")
def ask(body: AskRequest, api_key: str = Depends(verify_api_key)):
    check_rate_limit(api_key)   # tiêu chí 7 (429)
    check_budget()              # tiêu chí 8 (402)

    input_tokens = max(1, len(body.question) // 4)
    answer = llm_ask(body.question)
    output_tokens = max(1, len(answer) // 4)
    cost = record_cost(input_tokens, output_tokens)

    return {"question": body.question, "answer": answer, "cost_usd": cost}
