# backend/main.py

from contextlib import asynccontextmanager
import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles

from backend.api.evaluation import router as evaluation_router
from backend.api.history import router as history_router
from backend.api.optimize import router as optimize_router
from backend.api.maritime import router as maritime_router
from backend.database.db import initialize_database

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    try:
        initialize_database()
    except Exception:
        logger.exception("Database initialization failed; database-backed routes may be unavailable.")
    yield


app = FastAPI(
    title="PromptWiseAI API",
    description="Intelligent Student-Friendly Prompt Optimization Platform",
    version="2.0.0",
    lifespan=lifespan
)

# Spec-compliant CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(optimize_router)
app.include_router(history_router)
app.include_router(evaluation_router)
app.include_router(maritime_router)

if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/", include_in_schema=False)
def serve_frontend():
    index_file = FRONTEND_DIR / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file), media_type="text/html")
    return {
        "message": "PromptWiseAI FastAPI Backend is running",
        "version": "2.0.0"
    }


@app.get("/api/info")
def api_info():
    return {
        "message": "PromptWiseAI FastAPI Backend is running",
        "version": "2.0.0"
    }


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return Response(status_code=204)
