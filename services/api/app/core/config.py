from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


def _find_data_dir() -> Path:
    """
    Locate the project data directory.
    Supports local development and Docker.
    """
    here = Path(__file__).resolve()

    candidates = [
        Path.cwd() / "data",
        Path.cwd().parent / "data",
        Path.cwd().parent.parent / "data",
        here.parents[3] / "data",
        here.parents[2] / "data",
    ]

    for candidate in candidates:
        if (candidate / "processed" / "matches" / "matches.csv").exists():
            return candidate

    return candidates[0]


def _find_model_dir() -> Path:
    """
    Locate trained ML model artifacts.
    Supports local development and Docker.
    """
    here = Path(__file__).resolve()

    candidates = [
        Path.cwd() / "services" / "ml-engine" / "models",
        here.parents[3] / "ml-engine" / "models",
        Path("/app/models"),
    ]

    for candidate in candidates:
        if candidate.exists():
            return candidate

    return candidates[0]


class Settings(BaseSettings):
    # Application
    app_name: str = "BetWise AI"
    app_env: str = "development"
    app_debug: bool = True
    api_v1_prefix: str = "/api/v1"

    # Database
    database_url: str
    api_football_key: str | None = None

    # Data directories
    data_dir: Path = _find_data_dir()

    processed_matches: Path = (
        data_dir / "processed" / "matches" / "matches.csv"
    )

    processed_teams: Path = (
        data_dir / "processed" / "teams" / "teams.csv"
    )

    processed_competitions: Path = (
        data_dir / "processed" / "competitions" / "competitions.csv"
    )

    team_form: Path = (
        data_dir / "processed" / "statistics" / "team_form.csv"
    )

    match_features: Path = (
        data_dir / "training" / "features" / "match_features_v1.csv"
    )

    # Machine Learning
    betwise_model_dir: Path = _find_model_dir()

    # Authentication
    secret_key: str = "dev-secret-change-in-production"
    access_token_expire_minutes: int = 60

    # Frontend CORS
    cors_origins: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
