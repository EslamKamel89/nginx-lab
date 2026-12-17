import anyio
from fastapi import FastAPI, Response
from fastapi.responses import HTMLResponse

app = FastAPI()


@app.get("/", response_class=HTMLResponse)
async def home():
    return """
    <!DOCTYPE html>
    <html>
        <head>
            <title>Nginx Static Lab</title>
            <link rel="stylesheet" href="/static/style.547ce7db8584.css">
            <script src="/static/app.c9fdf252013b.js" defer></script>
        </head>
          <body>
            <h1>Nginx Static Lab</h1>
            <button id="load">Load Products</button>
            <pre id="output"></pre>
        </body>
    </html>
"""


@app.get("/api/products")
async def products(response: Response):
    await anyio.sleep(5)
    response.headers["Cache-Control"] = "public, max-age=30"
    return [
        {"id": 1, "name": "Laptop", "price": 1200},
        {"id": 2, "name": "Monitor", "price": 300},
    ]
