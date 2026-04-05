"""
FastAPI application entry point.
Finance Data Processing and Access Control System.
"""
import json
import logging
from datetime import datetime

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.database import check_db_connection, init_db
from app.routes import users, records


# Startup event
def startup_event():
    """Initialize database on startup."""
    init_db()


# Create FastAPI app
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage app lifecycle."""
    startup_event()
    yield


# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger("finance-backend")

app = FastAPI(
    title=settings.app_name,
    version=settings.api_version,
    description="A clean backend for Finance Data Processing and Access Control",
    lifespan=lifespan,
)


@app.middleware("http")
async def log_requests_and_wrap_response(request: Request, call_next):
    logger.info("%s %s", request.method, request.url.path)
    response = await call_next(request)

    content_type = response.headers.get("content-type", "")
    if response.status_code < 400 and "application/json" in content_type:
        body_bytes = b""
        if hasattr(response, "body_iterator"):
            async for chunk in response.body_iterator:
                body_bytes += chunk
        elif hasattr(response, "body") and response.body is not None:
            body_bytes = response.body

        if body_bytes:
            try:
                body = json.loads(body_bytes.decode("utf-8"))
            except Exception:
                return response

            if isinstance(body, dict) and "success" not in body and "error" not in body:
                return JSONResponse(content={"success": True, "data": body}, status_code=response.status_code)

            if isinstance(body, list):
                return JSONResponse(content={"success": True, "data": body}, status_code=response.status_code)

    return response


@app.exception_handler(StarletteHTTPException)
async def custom_http_exception_handler(request: Request, exc: StarletteHTTPException):
    logger.warning("HTTPException: %s %s %s", request.method, request.url.path, exc.detail)
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "error": exc.detail, "status_code": exc.status_code},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.warning("ValidationError: %s %s %s", request.method, request.url.path, exc.errors())
    return JSONResponse(
        status_code=422,
        content={"success": False, "error": "Invalid input", "status_code": 422, "details": exc.errors()},
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error: %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={"success": False, "error": "Internal server error", "status_code": 500},
    )


# Setup CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure as needed for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers
app.include_router(users.router)
app.include_router(records.router)


# Health check endpoint
@app.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint."""
    database_status = "connected" if check_db_connection() else "disconnected"
    return {
        "status": "ok",
        "database": database_status,
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }


@app.get("/", tags=["root"])
async def read_root():
    """Root endpoint."""
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.api_version,
        "docs": "/docs",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
    )