
from fastapi import Request
from starlette.responses import JSONResponse
from app.core.config import settings

async def redis_rate_limit_middleware(request: Request, call_next):
    # Fail open if Redis is unavailable so an infrastructure issue does not take down the API.
    # In production, use a shared gateway limiter and tune policy by API key / partner tier.
    redis_client = getattr(request.app.state, "redis", None)
    if redis_client and request.url.path not in ("/health", "/ready", "/metrics"):
        try:
            client_ip = request.client.host if request.client else "unknown"
            key = f"rl:{client_ip}:{request.url.path}"
            count = await redis_client.incr(key)
            if count == 1:
                await redis_client.expire(key, 60)
            if count > settings.rate_limit_per_minute:
                return JSONResponse(status_code=429, content={"detail":"Rate limit exceeded"})
        except Exception:
            pass
    return await call_next(request)
