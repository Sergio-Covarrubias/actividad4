from fastapi import APIRouter, HTTPException, Request, status
from pymongo import ReturnDocument

from ..collections import ACTIVITIES, GENRES, MOVIES, SALES
from ..schemas import GenreCreate, GenreOut, GenreUpdate
from ..util_bson import oid, str_id

router = APIRouter(prefix="/api/genres", tags=["genres"])


@router.get("", response_model=list[GenreOut])
async def list_genres(request: Request, q: str | None = None):
    db = request.app.state.mongo_db
    col = db[GENRES]
    filt: dict = {}
    if q and q.strip():
        filt["name"] = {"$regex": q.strip(), "$options": "i"}
    cursor = col.find(filt).sort("name", 1)
    out = []
    async for doc in cursor:
        d = str_id(doc)
        out.append(
            GenreOut(
                id=d["id"],
                name=d["name"],
                legacy_genre_id=d.get("legacy_genre_id"),
            )
        )
    return out


@router.post("", response_model=GenreOut, status_code=status.HTTP_201_CREATED)
async def create_genre(request: Request, body: GenreCreate):
    db = request.app.state.mongo_db
    col = db[GENRES]
    doc = {"name": body.name.strip()}
    res = await col.insert_one(doc)
    created = await col.find_one({"_id": res.inserted_id})
    d = str_id(created)
    return GenreOut(id=d["id"], name=d["name"], legacy_genre_id=d.get("legacy_genre_id"))


@router.put("/{genre_id}", response_model=GenreOut)
async def update_genre(request: Request, genre_id: str, body: GenreUpdate):
    if body.name is None:
        raise HTTPException(status_code=400, detail="Debe enviar al menos el campo name")
    db = request.app.state.mongo_db
    col = db[GENRES]
    try:
        _id = oid(genre_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    res = await col.find_one_and_update(
        {"_id": _id},
        {"$set": {"name": body.name.strip()}},
        return_document=ReturnDocument.AFTER,
    )
    if not res:
        raise HTTPException(status_code=404, detail="Género no encontrado")
    d = str_id(res)
    return GenreOut(id=d["id"], name=d["name"], legacy_genre_id=d.get("legacy_genre_id"))


@router.delete("/{genre_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_genre(request: Request, genre_id: str):
    db = request.app.state.mongo_db
    try:
        _id = oid(genre_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    gcol = db[GENRES]
    if not await gcol.find_one({"_id": _id}):
        raise HTTPException(status_code=404, detail="Género no encontrado")

    if await db[MOVIES].find_one({"genre_ids": _id}):
        raise HTTPException(
            status_code=409,
            detail="No se puede eliminar: hay películas que referencian este género.",
        )
    if await db[ACTIVITIES].find_one({"genre_id": _id}):
        raise HTTPException(
            status_code=409,
            detail="No se puede eliminar: hay actividades que referencian este género.",
        )
    if await db[SALES].find_one({"genre_id": _id}):
        raise HTTPException(
            status_code=409,
            detail="No se puede eliminar: hay ventas que referencian este género.",
        )

    await gcol.delete_one({"_id": _id})
    return None
