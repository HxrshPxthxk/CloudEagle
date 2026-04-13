"""FastAPI application entrypoint for the Country Information AI Agent."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.api.routes import router
from app.utils.logger import setup_logging
from app.config import get_settings

# Initialize logging
settings = get_settings()
setup_logging(settings.LOG_LEVEL)

# Create FastAPI app
app = FastAPI(
    title="Country Information AI Agent",
    description=(
        "An AI-powered agent that answers questions about countries "
        "using the REST Countries API and LangGraph."
    ),
    version="1.0.0",
)

# CORS middleware — permissive for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router)

# Mount frontend static files
app.mount("/static", StaticFiles(directory="frontend"), name="static")


@app.get("/")
async def serve_frontend():
    """Serve the frontend chat interface."""
    return FileResponse("frontend/index.html")
