import asyncio
import os
import socket
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, Request
from redis.asyncio import Redis

INSTANCE = os.getenv("INSTANCE_NAME", "unknown")
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")

NOT_READY = Path("/tmp/lab-not-ready")
UNAVAILABLE = Path("/tmp/lab-unavailable")


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = Redis.from_url(
        REDIS_URL,
        decode_responses=True,
    )
    yield
    await app.state.redis.aclose()


app = FastAPI(lifespan=lifespan)


@app.get("/")
async def root():
    return {
        "instance": INSTANCE,
        "hostname": socket.gethostname(),
        "pid": os.getpid(),
    }


@app.get("/health/live")
async def live():
    return {"status": "alive", "instance": INSTANCE}


@app.get("/health/ready")
async def ready():
    if NOT_READY.exists():
        raise HTTPException(503, "Instance not ready")

    return {"status": "ready", "instance": INSTANCE}


@app.get("/work")
async def work(delay: float = Query(default=0.05, ge=0, le=10)):
    if UNAVAILABLE.exists():
        raise HTTPException(503, f"{INSTANCE} unavailable")

    await asyncio.sleep(delay)

    return {
        "instance": INSTANCE,
        "delay": delay,
    }


@app.post("/charge")
async def charge(
    request: Request,
    operation_id: str,
    delay: float = Query(default=0, ge=0, le=10),
):
    # Intentionally NOT idempotent.
    # Every execution increments the shared counter.
    key = f"charge:{operation_id}"

    execution_number = await request.app.state.redis.incr(key)

    # The side effect has already happened.
    # Now simulate a slow downstream operation.
    await asyncio.sleep(delay)

    return {
        "instance": INSTANCE,
        "operation_id": operation_id,
        "execution_number": execution_number,
    }


@app.get("/ledger/{operation_id}")
async def ledger(operation_id: str, request: Request):
    count = await request.app.state.redis.get(f"charge:{operation_id}")

    return {
        "operation_id": operation_id,
        "executions": int(count or 0),
    }


@app.delete("/ledger/{operation_id}")
async def reset_ledger(operation_id: str, request: Request):
    await request.app.state.redis.delete(f"charge:{operation_id}")

    return {"reset": True}
