"""CyberShield AI FastAPI application entry point."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import admin, auth, reports, scans, settings_api, speech
from app.core.config import get_settings
from app.db.init_db import ensure_tables, seed_initial_admin, sync_model_versions
from app.db.session import SessionLocal
from app.services.risk_engine import get_risk_engine

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("cybershield.main")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    ensure_tables()
    db = SessionLocal()
    try:
        seed_initial_admin(db)
        sync_model_versions(db)
    finally:
        db.close()
    engine = get_risk_engine()
    logger.info("CyberShield AI started. Models loaded: %s", engine.models_ready)
    yield


settings = get_settings()

app = FastAPI(
    title="CyberShield AI API",
    description=(
        "AI-Powered Intelligent Cyber Fraud Detection, Risk Assessment and Prevention Platform. "
        "Note: AI predictions are probabilistic and cannot guarantee detection of every fraud."
    ),
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
)


# Security response headers middleware
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    return response


# Global safe exception handler (never leak internal tracebacks)
@app.exception_handler(Exception)
async def global_exception_handler(_request: Request, exc: Exception):
    logger.exception("Unhandled error: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred. Please try again shortly."},
    )


# Register API routers
prefix = settings.API_PREFIX
app.include_router(auth.router, prefix=prefix)
app.include_router(scans.router, prefix=prefix)
app.include_router(reports.router, prefix=prefix)
app.include_router(settings_api.router, prefix=prefix)
app.include_router(admin.router, prefix=prefix)
app.include_router(speech.router, prefix=prefix)


@app.get("/", tags=["Health"])
def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "operational",
        "docs": "/docs",
        "api_prefix": prefix,
    }


@app.get("/api/health", tags=["Health"])
def health_check():
    engine = get_risk_engine()
    return {
        "status": "ok",
        "environment": settings.ENVIRONMENT,
        "models_loaded": engine.models_ready,
    }
