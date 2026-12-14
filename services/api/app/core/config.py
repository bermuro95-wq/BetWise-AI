
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


def _find_data_dir() -> Path:
    here = Path(__file__).resolve()

    candidates = [
        here.parents[4] / "data",
        here.parents[3] / "data",
        Path.cwd() / "data",
        Path.cwd().parent / "data",
        Path.cwd().parent.parent / "data",
    ]

    for candidate in candidates:
        if (candidate / "processed" / "matches" / "matches.csv").exists():
            return candidate

    return candidates[0]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "BetWise AI"
    app_env: str = "development"
    app_debug: bool = True
    api_v1_prefix: str = "/api/v1"

    # PostgreSQL
    database_url: str

    # Data paths
    data_dir: Path = _find_data_dir()
    processed_matches: Path = data_dir / "processed" / "matches" / "matches.csv"
    processed_teams: Path = data_dir / "processed" / "teams" / "teams.csv"
    processed_competitions: Path = data_dir / "processed" / "competitions" / "competitions.csv"
    team_form: Path = data_dir / "processed" / "statistics" / "team_form.csv"
    match_features: Path = data_dir / "training" / "features" / "match_features_v1.csv"

    # Authentication
    secret_key: str = "dev-secret-change-in-production"
    access_token_expire_minutes: int = 60

    cors_origins: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]


@lru_cache
def get_settings() -> Settings:
    return Settings()
