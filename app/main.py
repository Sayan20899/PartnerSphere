from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from redis.asyncio import Redis

from app.core.config import settings
from app.core.observability import metrics_endpoint, metrics_middleware
from app.core.rate_limit import redis_rate_limit_middleware
from app.db import Base, engine
from app.models import entities
from app.api.routes import auth, referrals, bookings, commissions

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="B2B travel partnership and affiliate platform reference implementation.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["*"],
)
app.middleware("http")(metrics_middleware)
app.middleware("http")(redis_rate_limit_middleware)

@app.on_event("startup")
async def startup():
    # Local demo convenience. Use reviewed Alembic migrations in deployed environments.
    Base.metadata.create_all(bind=engine)
    app.state.redis = Redis.from_url(settings.redis_url, decode_responses=True)

@app.on_event("shutdown")
async def shutdown():
    client = getattr(app.state, "redis", None)
    if client:
        await client.aclose()

@app.get("/health", tags=["operations"])
def health():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected", "environment": settings.environment}
    except Exception:
        return {"status": "degraded", "database": "unavailable"}

@app.get("/ready", tags=["operations"])
def ready():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"status": "ready"}

app.add_api_route("/metrics", metrics_endpoint, methods=["GET"], include_in_schema=False)
app.include_router(auth.router, prefix=settings.api_v1_prefix)
app.include_router(referrals.router, prefix=settings.api_v1_prefix)
app.include_router(bookings.router, prefix=settings.api_v1_prefix)
app.include_router(commissions.router, prefix=settings.api_v1_prefix)
