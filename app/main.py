from fastapi import FastAPI
from .routers import index, export

app = FastAPI(title="Equal-Weighted Stock Index API")

app.include_router(index.router)
app.include_router(export.router)
