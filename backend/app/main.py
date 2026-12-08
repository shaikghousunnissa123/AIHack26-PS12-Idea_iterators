"""Main FastAPI application entry point for PS-12 Energy AI."""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.app.api.routes import (
    anomalies,
    data,
    energy,
    forecasting,
    optimisation,
    reports,
    settings as settings_route,
)
from backend.app.config import settings
from backend.app.core.database import init_db
from backend.app.core.logging import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    logger.info("PS-12 Energy AI backend initialized.")
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description="Industrial Energy Optimisation and Anomaly Detection",
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

# Configurable CORS origins (defaults to http://localhost:5173)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error. Check backend logs for details."},
    )


app.include_router(data.router)
app.include_router(energy.router)
app.include_router(forecasting.router)
app.include_router(anomalies.router)
app.include_router(optimisation.router)
app.include_router(reports.router)
app.include_router(settings_route.router)


@app.get("/")
def home():
    return {
        "message": "PS-12 Energy AI Backend is running!",
        "status": "success",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "project": "PS-12 Industrial Energy Optimisation",
    }
