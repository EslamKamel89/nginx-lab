import asyncio
from datetime import datetime, timezone
from email.utils import format_datetime, parsedate_to_datetime
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI, Request, Response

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


catalog = [
    {"id": 1, "name": "Laptop", "price": 1200},
    {"id": 2, "name": "Monitor", "price": 300},
]

catalog_version = uuid4().hex
catalog_updated_at = datetime.now(timezone.utc).replace(microsecond=0)


@app.get("/catalog")
async def get_catalog(request: Request, response: Response):
    etag = f'"{catalog_version}"'
    headers = {
        "Cache-Control": "public, max-age=10",
        "ETag": etag,
        "Last-Modified": format_datetime(catalog_updated_at, usegmt=True),
    }
    if_none_match = request.headers.get("If-None-Match")
    if_modified_since = request.headers.get("If-Modified-Since")

    not_modified = False

    if if_none_match is not None:
        not_modified = if_none_match == etag

    elif if_modified_since:
        try:
            not_modified = catalog_updated_at <= parsedate_to_datetime(
                if_modified_since
            )
        except (ValueError, TypeError, OverflowError):
            pass

    if not_modified:
        print("Catalog unchanged: returning 304", flush=True)
        return Response(status_code=304, headers=headers)

    print("Generating catalog response", flush=True)

    await asyncio.sleep(2)

    response.headers.update(headers)

    return {"products": catalog}


@app.post("/catalog/price")
async def update_price(price: int):
    global catalog_version, catalog_updated_at

    catalog[0]["price"] = price

    catalog_version = uuid4().hex
    catalog_updated_at = datetime.now(timezone.utc).replace(microsecond=0)

    return {
        "price": price,
        "version": catalog_version,
    }


@app.get("/account")
async def account(request: Request, response: Response):
    user = request.headers.get("X-Demo-User", "anonymous")
    # response.headers["Cache-Control"] = "public, max-age=60"
    response.headers["Cache-Control"] = "private, no-store"
    return {
        "user": user,
        "balance": 1000 if user == "Eslam" else 50,
    }
