from fastapi import APIRouter, Request

from ..collections import ACTORS
from ..schemas import ActorOut

router = APIRouter(prefix="/api/actors", tags=["actors"])


@router.get("", response_model=list[ActorOut])
async def list_actors(request: Request):
    db = request.app.state.mongo_db
    cursor = db[ACTORS].find({}).sort("name", 1)
    out: list[ActorOut] = []
    async for doc in cursor:
        out.append(ActorOut(id=str(doc["_id"]), name=doc["name"]))
    return out
