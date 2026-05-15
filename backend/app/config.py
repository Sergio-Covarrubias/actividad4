from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = Field(..., validation_alias="DATABASE_URL")
    mongodb_db: str | None = Field(default=None, validation_alias="MONGODB_DB")
    frontend_url: str = Field(
        default="http://127.0.0.1:5500",
        validation_alias="FRONTEND_URL",
    )
    env: str = Field(default="development", validation_alias="ENV")


def get_database_name(settings: Settings) -> str:
    if settings.mongodb_db:
        return settings.mongodb_db
    from pymongo.uri_parser import parse_uri

    parsed = parse_uri(settings.database_url)
    name = parsed.get("database")
    if name:
        return name
    return "moviestream"
