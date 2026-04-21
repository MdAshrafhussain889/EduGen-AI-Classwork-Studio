"""
main.py — FastAPI Application Entry Point
Updated Version: Fixed .env loading from project root
"""

import logging
import sys
import os
from pathlib import Path
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# ─────────────────────────────────────────────────────────────
# Load .env from PROJECT ROOT (classwork_ollama/.env)
# backend/app/main.py -> parents[2] = classwork_ollama
# ─────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parents[2]
ENV_PATH = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_PATH)

# Import after dotenv loads
from app.api.classwork import router as classwork_router


# ─────────────────────────────────────────────────────────────
# Logging Setup
# ─────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("app.log", encoding="utf-8"),
    ],
)

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────
# Lifespan Events
# ─────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    model = os.getenv("MODEL_NAME", "google/gemma-4-26b-a4b-it:free")
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()

    logger.info("=" * 60)
    logger.info("  Classwork Generator API — Starting up")
    logger.info(f"  Model  : {model}")
    logger.info(
        f"  API Key: {'✓ set' if api_key else '✗ MISSING — set OPENROUTER_API_KEY in .env'}"
    )
    logger.info("  Docs   : http://localhost:8000/docs")
    logger.info("=" * 60)

    yield

    logger.info("Shutting down.")


# ─────────────────────────────────────────────────────────────
# FastAPI App
# ─────────────────────────────────────────────────────────────
app = FastAPI(
    title="Classwork Generator API",
    version="3.1.0",
    description=(
        "Upload chapter PDF and generate structured classwork questions "
        "using OpenRouter Gemma 4 Free Model."
    ),
    lifespan=lifespan,
)

# ─────────────────────────────────────────────────────────────
# CORS
# ─────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────────────────────────
# Routes
# ─────────────────────────────────────────────────────────────
app.include_router(classwork_router, prefix="/generate", tags=["Classwork"])


@app.get("/", tags=["Root"])
def root():
    return {
        "status": "running",
        "docs": "/docs",
        "model": os.getenv("MODEL_NAME"),
    }


@app.get("/health", tags=["Health"])
def health():
    return {
        "status": "healthy",
        "api_key_loaded": bool(os.getenv("OPENROUTER_API_KEY", "").strip()),
        "env_file": str(ENV_PATH),
    }