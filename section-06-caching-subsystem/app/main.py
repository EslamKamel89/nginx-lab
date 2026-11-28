import asyncio

from fastapi import FastAPI

app = FastAPI()
execution_count = 0


@app.get("/products")
async def get_products():
    global execution_count
    execution_count += 1
    current_execution = execution_count
    await asyncio.sleep(2)
    return {
        "products": [
            {"id": 1, "name": "Laptop", "price": 1200},
            {"id": 2, "name": "Monitor", "price": 300},
        ],
        "execution_count": current_execution,
    }
