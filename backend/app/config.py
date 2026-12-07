import os
from dataclasses import dataclass
from functools import lru_cache
from urllib.parse import urlsplit

from sqlalchemy.engine import make_url
from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    database_url: str
    allowed_origins: str
    smtp_host: str
    smtp_port: int
    smtp_username: str
    smtp_password: str
    smtp_use_tls: bool
    email_from: str
    business_email: str
    app_env: str
    log_level: str

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    load_dotenv()
    app_env = os.getenv("APP_ENV", "development").lower()
    database_url = os.getenv("DATABASE_URL", "")
    if not database_url and app_env != "production":
        database_url = "postgresql+psycopg://jumbo:replace-me@localhost:5432/jumbo"
    allowed_origins = os.getenv(
        "ALLOWED_ORIGINS",
        "https://jumbo-lifting-solutions.vercel.app" if app_env == "production" else "http://localhost:5173",
    )
    smtp_host = os.getenv("SMTP_HOST", "smtp.example.com")
    email_from = os.getenv("EMAIL_FROM", "website@example.com")
    business_email = os.getenv("BUSINESS_EMAIL", "business@example.com")
    smtp_default = "" if app_env == "production" else "replace-me"
    smtp_username = os.getenv("SMTP_USERNAME", smtp_default)
    smtp_password = os.getenv("SMTP_PASSWORD", smtp_default)

    if app_env == "production":
        missing = [
            name
            for name, value in {
                "DATABASE_URL": database_url,
                "ALLOWED_ORIGINS": allowed_origins,
                "SMTP_HOST": smtp_host,
                "EMAIL_FROM": email_from,
                "BUSINESS_EMAIL": business_email,
            }.items()
            if not value.strip()
        ]
        placeholders = {
            "DATABASE_URL": not database_url or "replace-me" in database_url or "localhost" in database_url,
            "ALLOWED_ORIGINS": "http://localhost" in allowed_origins or "*" in allowed_origins,
            "SMTP_HOST": smtp_host == "smtp.example.com",
            "EMAIL_FROM": email_from == "website@example.com",
            "BUSINESS_EMAIL": business_email == "business@example.com",
        }
        missing.extend(name for name, is_placeholder in placeholders.items() if is_placeholder)
        for origin in (item.strip() for item in allowed_origins.split(",")):
            parsed_origin = urlsplit(origin)
            if parsed_origin.scheme != "https" or not parsed_origin.netloc or parsed_origin.path:
                missing.append("ALLOWED_ORIGINS must contain HTTPS origins only")
                break
        if smtp_username == "replace-me" and smtp_password == "replace-me":
            missing.append("SMTP_USERNAME and SMTP_PASSWORD must be replaced or omitted")
        if bool(smtp_username) != bool(smtp_password):
            missing.append("SMTP_USERNAME and SMTP_PASSWORD must be configured together")
        if missing:
            raise ValueError(
                "Production configuration is incomplete: " + ", ".join(dict.fromkeys(missing))
            )

    return Settings(
        database_url=sqlalchemy_url(database_url),
        allowed_origins=allowed_origins,
        smtp_host=smtp_host,
        smtp_port=int(os.getenv("SMTP_PORT", "587")),
        smtp_username=smtp_username,
        smtp_password=smtp_password,
        smtp_use_tls=os.getenv("SMTP_USE_TLS", "true").lower() in {"1", "true", "yes", "on"},
        email_from=email_from,
        business_email=business_email,
        app_env=app_env,
        log_level=os.getenv("LOG_LEVEL", "INFO"),
    )


def sqlalchemy_url(url: str) -> str:
    """Select the installed psycopg 3 driver when a provider URL omits a driver."""
    parsed = make_url(url)
    if parsed.drivername in {"postgres", "postgresql"}:
        parsed = parsed.set(drivername="postgresql+psycopg")
    return parsed.render_as_string(hide_password=False)


settings = get_settings()
