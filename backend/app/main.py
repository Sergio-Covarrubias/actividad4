from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import Settings
from .db import lifespan
from .routers import actors, genres, movies


def create_app() -> FastAPI:
    app = FastAPI(title="MovieStream API", lifespan=lifespan)

    settings = Settings()
    origins = [settings.frontend_url.strip().rstrip("/")]
    regex = None
    if settings.env.lower() == "development":
        regex = r"^http://(localhost|127\.0\.0\.1)(:\d+)?$"

    cors_kwargs: dict = {
        "allow_origins": origins,
        "allow_credentials": True,
        "allow_methods": ["*"],
        "allow_headers": ["*"],
    }
    if regex:
        cors_kwargs["allow_origin_regex"] = regex

    app.add_middleware(CORSMiddleware, **cors_kwargs)

    app.include_router(genres.router)
    app.include_router(movies.router)
    app.include_router(actors.router)

    @app.get("/api/health")
    async def health():
        return {"status": "ok"}

    return app


app = create_app()
