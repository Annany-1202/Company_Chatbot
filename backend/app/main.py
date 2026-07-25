"""
Enterprise RAG AI Assistant - FastAPI Main Application
"""

import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.database import init_db
from app.chat_router import router as chat_router
from app.conversation_router import router as conversation_router
from app.ingestion_router import router as ingestion_router
from app.folder_watcher import start_folder_watcher, stop_folder_watcher

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

IMAGE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "images")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    # Startup
    logger.info("Starting Enterprise RAG AI Assistant...")
    init_db()
    logger.info("Database initialized.")
    start_folder_watcher()
    logger.info("Folder watcher started.")
    os.makedirs(IMAGE_DIR, exist_ok=True)
    yield
    # Shutdown
    stop_folder_watcher()
    logger.info("Application shut down.")


app = FastAPI(
    title="Enterprise RAG AI Assistant",
    description="Private AI assistant with RAG for internal company documents.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS - allow the React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve images as static files
app.mount("/images", StaticFiles(directory=IMAGE_DIR), name="images")

# Include routers
app.include_router(chat_router, tags=["Chat"])
app.include_router(conversation_router, tags=["Conversations"])
app.include_router(ingestion_router, tags=["Ingestion"])


@app.get("/")
def root():
    return {
        "message": "Enterprise RAG AI Assistant API",
        "docs": "/docs",
        "version": "1.0.0",
    }


@app.get("/health")
async def health():
    from app.llm_interface import check_ollama_health
    ollama_ok = await check_ollama_health()
    return {
        "status": "ok",
        "ollama": "connected" if ollama_ok else "disconnected",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
