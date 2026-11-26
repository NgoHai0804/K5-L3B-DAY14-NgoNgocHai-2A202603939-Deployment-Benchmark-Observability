"""
Rate limiting (tiêu chí 7).

- Mỗi API key tối đa RATE_LIMIT_PER_MINUTE request trong 60 giây (sliding window).
- Vượt giới hạn -> HTTP 429 kèm header Retry-After.
- State lưu trong Redis (sorted set) để mọi worker / instance dùng chung và
  vẫn còn sau khi restart agent.
"""
import time
import uuid

from fastapi import HTTPException

from app.config import settings
from app.redis_client import r


def check_rate_limit(key: str) -> None:
    now = time.time()
    window_start = now - 60
    redis_key = f"ratelimit:{key}"

    # Xoá request cũ ngoài cửa sổ 60s, rồi đếm số request còn lại
    pipe = r.pipeline()
    pipe.zremrangebyscore(redis_key, 0, window_start)
    pipe.zcard(redis_key)
    _, count = pipe.execute()

    if count >= settings.rate_limit_per_minute:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded",
            headers={"Retry-After": "60"},
        )

    # Ghi nhận request này (member phải UNIQUE nên dùng uuid)
    pipe = r.pipeline()
    pipe.zadd(redis_key, {f"{now}:{uuid.uuid4().hex}": now})
    pipe.expire(redis_key, 60)
    pipe.execute()
