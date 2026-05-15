from contextlib import asynccontextmanager

from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient

from .config import Settings, get_database_name
from .mongo_tls import mongo_client_kwargs


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = Settings()
    app.state.settings = settings
    client = AsyncIOMotorClient(settings.database_url, **mongo_client_kwargs())
    app.state.mongo_client = client
    app.state.mongo_db = client[get_database_name(settings)]
    yield
    client.close()
