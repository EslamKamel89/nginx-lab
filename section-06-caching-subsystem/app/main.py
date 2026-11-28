import asyncio
from typing import Literal

from fastapi import FastAPI, Response

app = FastAPI()
execution_count = 0

CACHE_POLICIES = {
    "public": "public, max-age=30",
    "private": "private, max-age=30",
    "no-cache": "no-cache",
    "no-store": "no-store",
    "shared": "public, max-age=10, s-maxage=60",
    "revalidate": "public, max-age=10, must-revalidate",
}


@app.get("/products")
async def get_products(
    response: Response,
    page: int = 1,
    policy: Literal[
        "public", "private", "no-cache", "no-store", "shared", "revalidate"
    ] = "public",
):
    global execution_count
    execution_count += 1
    current_execution = execution_count
    await asyncio.sleep(2)
    response.headers["Cache-Control"] = CACHE_POLICIES[policy]
    return {
        "page": page,
        "policy": policy,
        "products": [
            {"id": 1, "name": "Laptop", "price": 1200},
            {"id": 2, "name": "Monitor", "price": 300},
        ],
        "execution_count": current_execution,
    }
