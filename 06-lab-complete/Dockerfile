# ============================================================
# Production Dockerfile — multi-stage, slim, non-root, < 500 MB
# ============================================================

# ── Stage 1: builder — cài dependencies ──────────────────────────────
FROM python:3.11-slim AS builder

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt


# ── Stage 2: runtime — chỉ copy kết quả, user non-root ───────────────
FROM python:3.11-slim AS runtime

# Tạo non-root user
RUN groupadd -r appuser && useradd -r -g appuser -m appuser

WORKDIR /app

# Copy packages đã cài từ builder sang /usr/local
COPY --from=builder /install /usr/local

# Copy source code
COPY app ./app
COPY utils ./utils

RUN chown -R appuser:appuser /app

USER appuser

ENV PYTHONPATH=/app
EXPOSE 8000

# Health check gọi GET /health
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

# Lắng nghe theo biến PORT; exec để uvicorn là PID 1 (nhận SIGTERM khi docker stop)
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 2"]
