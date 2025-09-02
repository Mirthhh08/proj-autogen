"""
Main FastAPI application for Fible.ai with Llama support.
"""
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
import uvicorn

from fible_ai.config import settings
from fible_ai.api.routes import podcast, websocket
from fible_ai.utils.logger import configure_logging, get_logger

configure_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""

    logger.info("Starting Fible.ai application with Llama support", version=settings.app_version)

    try:
        yield
    finally:
        logger.info("Shutting down Fible.ai application")


# Create FastAPI application
app = FastAPI(
    **settings.fastapi_kwargs,
    description="""
    🎙️ **Fible.ai** - AI-Powered Real-time Podcast Generation Platform (Llama Edition)

    Create engaging podcast conversations between AI agents powered by Llama models.

    ## Features

    * **Real-time AI Conversations**: Two AI agents engage in natural podcast discussions
    * **Llama Models**: Powered by local Llama models via Ollama
    * **WebSocket Streaming**: Watch conversations unfold in real-time
    * **No API Keys Required**: Run completely locally with Ollama
    * **Multiple Topics**: Generate podcasts on any topic

    ## Requirements

    * Ollama installed and running locally
    * Llama model downloaded (e.g., llama3.2:3b)

    Built with FastAPI, Ollama, and local Llama models.
    """,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.debug else ["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add processing time header to responses."""
    import time

    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time

    response.headers["X-Process-Time"] = str(process_time)

    logger.info(
        "HTTP request processed",
        method=request.method,
        url=str(request.url),
        status_code=response.status_code,
        process_time=process_time
    )

    return response


# Include API routers
app.include_router(podcast.router)
app.include_router(websocket.router)


@app.get("/", include_in_schema=False)
async def root():
    """Root endpoint - redirect to docs."""
    return RedirectResponse(url="/docs")


@app.get("/health", tags=["system"])
async def health_check():
    """Health check endpoint."""

    try:
        from fible_ai.core.ollama_client import ollama_client
        ollama_available = await ollama_client.is_available()

        return {
            "status": "healthy" if ollama_available else "degraded",
            "app_name": settings.app_name,
            "version": settings.app_version,
            "environment": "development" if settings.debug else "production",
            "ollama_configured": True,
            "ollama_available": ollama_available,
            "ollama_host": settings.ollama_host,
            "ollama_model": settings.ollama_model
        }
    except Exception as e:
        logger.error("Health check failed", error=str(e))
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "unhealthy",
                "error": str(e)
            }
        )


# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""

    logger.error(
        "Unhandled exception",
        url=str(request.url),
        method=request.method,
        error=str(exc),
        exc_info=True
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": "Internal server error",
            "message": str(exc) if settings.debug else "An unexpected error occurred"
        }
    )


if __name__ == "__main__":
    uvicorn.run(
        "fible_ai.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.reload,
        log_level=settings.log_level.lower()
    )
