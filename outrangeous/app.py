from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from outrangeous.api.router import router

app = FastAPI(
    title="Outrangeous",
    description="CRUD API",
    version="0.1.0",
)

app.include_router(router)

PUBLIC_DIR = Path(__file__).resolve().parent.parent / "public"
app.mount("/", StaticFiles(directory=PUBLIC_DIR, html=True), name="static")
