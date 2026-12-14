
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import competitions, matches, predictions, teams
from app.core.config import get_settings
from app.db.session import check_database_connection, close_database_connection
from app.schemas.match import HealthResponse
from app.services.data_loader import get_store


settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Check PostgreSQL connection when the API starts.
    await check_database_connection()

    # Load existing football CSV data.
    get_store()

    print("BetWise AI API started successfully.")
    print("PostgreSQL connection: OK")
    print("CSV data store: loaded")

    yield

    # Close PostgreSQL connection pool when the API stops.
    await close_database_connection()

    print("BetWise AI API shut down successfully.")


app = FastAPI(
    title=settings.app_name,
    description="AI-Powered Football Analytics and Prediction Platform - API",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=(
        settings.cors_origins + ["*"]
        if settings.app_debug
        else settings.cors_origins
    ),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# API routers
app.include_router(matches.router, prefix=settings.api_v1_prefix)
app.include_router(competitions.router, prefix=settings.api_v1_prefix)
app.include_router(teams.router, prefix=settings.api_v1_prefix)
app.include_router(predictions.router, prefix=settings.api_v1_prefix)


@app.get("/health", response_model=HealthResponse, tags=["system"])
def health():
    store = get_store()
    stats = store.health_stats()

    return HealthResponse(
        status="ok",
        app=settings.app_name,
        env=settings.app_env,
        matches_loaded=stats["matches_loaded"],
        teams_loaded=stats["teams_loaded"],
        competitions_loaded=stats["competitions_loaded"],
        data_date_range=stats["data_date_range"],
        timestamp=datetime.now(timezone.utc),
    )


@app.get("/", tags=["system"])
def root():
    return {
        "name": settings.app_name,
        "version": "0.1.0",
        "docs": "/docs",
        "health": "/health",
        "api": settings.api_v1_prefix,
        "database": "PostgreSQL",
    }
