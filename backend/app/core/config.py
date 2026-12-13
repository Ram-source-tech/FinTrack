"""Small environment-backed settings object (no dotenv runtime dependency)."""
from dataclasses import dataclass
import os
from pathlib import Path


def _load_local_env() -> None:
    """Load a nearby .env file without overriding explicitly exported variables."""
    candidates = [Path.cwd() / ".env", Path(__file__).resolve().parents[2] / ".env"]
    for path in candidates:
        if not path.is_file():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key, value = key.strip(), value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value
        break


_load_local_env()


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "FinTrack API")
    environment: str = os.getenv("ENVIRONMENT", "development")
    api_prefix: str = os.getenv("API_PREFIX", "/api")
    database_url: str = os.getenv("DATABASE_URL", "mysql+pymysql://fintrack:change-me@127.0.0.1:3306/fintrack?charset=utf8mb4")
    jwt_secret_key: str = os.getenv("JWT_SECRET_KEY", "CHANGE_THIS_TO_A_LONG_RANDOM_SECRET_BEFORE_DEPLOYMENT")
    auth_mode: str = os.getenv("AUTH_MODE", "anonymous")
    anonymous_user_email: str = os.getenv("ANONYMOUS_USER_EMAIL", "shared@fintrack.example.com")
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    cors_origins: str = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
