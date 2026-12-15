
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.api.v1 import competitions, matches, predictions, teams
from app.core.config import get_settings
from app.db.session import (
    engine,
    check_database_connection,
    close_database_connection,
)
from app.schemas.match import HealthResponse
from app.services.ml_predictor import ml_predictor


settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Verify the PostgreSQL connection at startup.
    await check_database_connection()

    print("Supabase PostgreSQL connection: OK")

    # Load the five trained ML models.
    try:
        ml_predictor.load()

        app.state.ml_models_loaded = True

        print("BetWise AI ML models loaded successfully.")
        print(f"Model version: {ml_predictor.MODEL_VERSION}")
        print(f"Models loaded: {len(ml_predictor.models)}")
        print(f"Features available: {len(ml_predictor.feature_cols)}")

    except Exception as exc:
        app.state.ml_models_loaded = False

        print(f"WARNING: ML models could not be loaded: {exc}")
        print("The API will use the statistical fallback where possible.")

    print("BetWise AI API started successfully.")

    yield

    # Release ML model references.
    ml_predictor.unload()

    # Close the database connection pool.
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
async def health():
    query = text("""
        SELECT
            (SELECT COUNT(*) FROM matches) AS matches_loaded,
            (SELECT COUNT(*) FROM teams) AS teams_loaded,
            (SELECT COUNT(*) FROM competitions) AS competitions_loaded,
            (
                SELECT
                    CASE
                        WHEN COUNT(*) = 0 THEN NULL
                        ELSE
                            TO_CHAR(MIN(match_date), 'YYYY-MM-DD')
                            || ' → ' ||
                            TO_CHAR(MAX(match_date), 'YYYY-MM-DD')
                    END
                FROM matches
            ) AS data_date_range
    """)

    async with engine.connect() as connection:
        result = await connection.execute(query)
        stats = result.mappings().one()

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
        "ml_models": (
            "loaded"
            if getattr(app.state, "ml_models_loaded", False)
            else "unavailable"
        ),
    }
