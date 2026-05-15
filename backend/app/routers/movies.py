from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, HTTPException, Request, status
from pymongo import ReturnDocument

from ..collections import ACTORS, GENRES, MOVIES
from ..schemas import (
    CastResolved,
    GenreResolved,
    MovieCreate,
    MovieOut,
    MovieUpdate,
)
from ..util_bson import oid

router = APIRouter(prefix="/api/movies", tags=["movies"])


async def _ensure_genres_exist(db, genre_ids: list[ObjectId]) -> None:
    if not genre_ids:
        return
    col = db[GENRES]
    count = await col.count_documents({"_id": {"$in": genre_ids}})
    if count != len(set(genre_ids)):
        raise HTTPException(
            status_code=400,
            detail="Uno o más genre_ids no existen en la colección genres.",
        )


async def _ensure_actors_exist(db, actor_ids: list[ObjectId]) -> None:
    if not actor_ids:
        return
    col = db[ACTORS]
    count = await col.count_documents({"_id": {"$in": actor_ids}})
    if count != len(set(actor_ids)):
        raise HTTPException(
            status_code=400,
            detail="Uno o más actores en cast no existen en la colección actors.",
        )


def _opening_to_datetime(value):
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    return datetime(value.year, value.month, value.day, tzinfo=timezone.utc)


def _doc_from_create(body: MovieCreate) -> dict:
    genre_oids = [oid(g) for g in body.genre_ids]
    cast_docs = []
    for line in body.cast:
        cast_docs.append({"actor_id": oid(line.actor_id), "role": line.role})
    return {
        "title": body.title.strip(),
        "sku": body.sku,
        "year": body.year,
        "summary": body.summary,
        "runtime": body.runtime,
        "opening_date": _opening_to_datetime(body.opening_date),
        "list_price": body.list_price,
        "views": body.views,
        "image_url": body.image_url,
        "wiki_article": body.wiki_article,
        "main_subject": body.main_subject,
        "gross": body.gross,
        "budget": body.budget,
        "genre_ids": genre_oids,
        "cast": cast_docs,
        "crew": body.crew,
        "studio": body.studio,
        "awards": body.awards,
        "nominations": body.nominations,
    }


async def _to_movie_out(db, doc: dict) -> MovieOut:
    d = dict(doc)
    mid = str(d.pop("_id"))
    genre_ids = [str(x) for x in d.get("genre_ids") or []]
    genres: list[GenreResolved] = []
    if genre_ids:
        oids = [ObjectId(g) for g in genre_ids]
        cursor = db[GENRES].find({"_id": {"$in": oids}})
        gmap: dict[str, str] = {}
        async for g in cursor:
            gmap[str(g["_id"])] = g["name"]
        for gid in genre_ids:
            name = gmap.get(gid, "?")
            genres.append(GenreResolved(id=gid, name=name))

    cast_out: list[CastResolved] = []
    for line in d.get("cast") or []:
        aid = line.get("actor_id")
        role = line.get("role", "")
        if isinstance(aid, ObjectId):
            actor = await db[ACTORS].find_one({"_id": aid})
            aname = actor["name"] if actor else "?"
            cast_out.append(
                CastResolved(actor_id=str(aid), actor_name=aname, role=role)
            )

    return MovieOut(
        id=mid,
        legacy_movie_id=d.get("legacy_movie_id"),
        title=d.get("title", ""),
        sku=d.get("sku"),
        year=d.get("year"),
        summary=d.get("summary"),
        runtime=d.get("runtime"),
        opening_date=d.get("opening_date"),
        list_price=d.get("list_price"),
        views=d.get("views"),
        image_url=d.get("image_url"),
        wiki_article=d.get("wiki_article"),
        main_subject=d.get("main_subject"),
        gross=d.get("gross"),
        budget=d.get("budget"),
        genre_ids=genre_ids,
        genres=genres,
        cast=cast_out,
        crew=d.get("crew") or [],
        studio=d.get("studio"),
        awards=d.get("awards") or [],
        nominations=d.get("nominations") or [],
    )


@router.get("", response_model=list[MovieOut])
async def list_movies(
    request: Request,
    q: str | None = None,
    genre_id: str | None = None,
):
    db = request.app.state.mongo_db
    col = db[MOVIES]
    filt: dict = {}
    if q and q.strip():
        filt["title"] = {"$regex": q.strip(), "$options": "i"}
    if genre_id and genre_id.strip():
        try:
            filt["genre_ids"] = oid(genre_id.strip())
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e)) from e
    cursor = col.find(filt).sort("title", 1)
    out: list[MovieOut] = []
    async for doc in cursor:
        out.append(await _to_movie_out(db, doc))
    return out


@router.get("/{movie_id}", response_model=MovieOut)
async def get_movie(request: Request, movie_id: str):
    db = request.app.state.mongo_db
    try:
        _id = oid(movie_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    doc = await db[MOVIES].find_one({"_id": _id})
    if not doc:
        raise HTTPException(status_code=404, detail="Película no encontrada")
    return await _to_movie_out(db, doc)


@router.post("", response_model=MovieOut, status_code=status.HTTP_201_CREATED)
async def create_movie(request: Request, body: MovieCreate):
    db = request.app.state.mongo_db
    try:
        genre_oids = [oid(g) for g in body.genre_ids]
        cast_oids = [oid(c.actor_id) for c in body.cast]
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    await _ensure_genres_exist(db, genre_oids)
    await _ensure_actors_exist(db, cast_oids)
    doc = _doc_from_create(body)
    res = await db[MOVIES].insert_one(doc)
    created = await db[MOVIES].find_one({"_id": res.inserted_id})
    return await _to_movie_out(db, created)


@router.put("/{movie_id}", response_model=MovieOut)
async def update_movie(request: Request, movie_id: str, body: MovieUpdate):
    db = request.app.state.mongo_db
    try:
        _id = oid(movie_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    existing = await db[MOVIES].find_one({"_id": _id})
    if not existing:
        raise HTTPException(status_code=404, detail="Película no encontrada")

    updates: dict = {}
    if body.title is not None:
        updates["title"] = body.title.strip()
    if body.sku is not None:
        updates["sku"] = body.sku
    if body.year is not None:
        updates["year"] = body.year
    if body.summary is not None:
        updates["summary"] = body.summary
    if body.runtime is not None:
        updates["runtime"] = body.runtime
    if body.opening_date is not None:
        updates["opening_date"] = _opening_to_datetime(body.opening_date)
    if body.list_price is not None:
        updates["list_price"] = body.list_price
    if body.views is not None:
        updates["views"] = body.views
    if body.image_url is not None:
        updates["image_url"] = body.image_url
    if body.wiki_article is not None:
        updates["wiki_article"] = body.wiki_article
    if body.main_subject is not None:
        updates["main_subject"] = body.main_subject
    if body.gross is not None:
        updates["gross"] = body.gross
    if body.budget is not None:
        updates["budget"] = body.budget
    if body.genre_ids is not None:
        try:
            gids = [oid(g) for g in body.genre_ids]
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e)) from e
        await _ensure_genres_exist(db, gids)
        updates["genre_ids"] = gids
    if body.cast is not None:
        try:
            aids = [oid(c.actor_id) for c in body.cast]
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e)) from e
        await _ensure_actors_exist(db, aids)
        updates["cast"] = [
            {"actor_id": oid(c.actor_id), "role": c.role} for c in body.cast
        ]
    if body.crew is not None:
        updates["crew"] = body.crew
    if body.studio is not None:
        updates["studio"] = body.studio
    if body.awards is not None:
        updates["awards"] = body.awards
    if body.nominations is not None:
        updates["nominations"] = body.nominations

    if not updates:
        return await _to_movie_out(db, existing)

    res = await db[MOVIES].find_one_and_update(
        {"_id": _id},
        {"$set": updates},
        return_document=ReturnDocument.AFTER,
    )
    return await _to_movie_out(db, res)


@router.delete("/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_movie(request: Request, movie_id: str):
    db = request.app.state.mongo_db
    try:
        _id = oid(movie_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    result = await db[MOVIES].delete_one({"_id": _id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Película no encontrada")
    return None
