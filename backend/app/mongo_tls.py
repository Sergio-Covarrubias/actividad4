"""Opciones de cliente recomendadas por MongoDB Atlas (TLS + Stable API)."""

import certifi
from pymongo.server_api import ServerApi


def mongo_client_kwargs() -> dict:
    return {
        "server_api": ServerApi("1"),
        "tlsCAFile": certifi.where(),
    }
