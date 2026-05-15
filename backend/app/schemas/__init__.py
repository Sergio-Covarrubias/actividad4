from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, Field


class GenreCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)


class GenreUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=128)


class GenreOut(BaseModel):
    id: str
    name: str
    legacy_genre_id: int | None = None


class CastLine(BaseModel):
    actor_id: str
    role: str = Field(..., min_length=1, max_length=256)


class MovieCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=512)
    sku: str | None = Field(default=None, max_length=64)
    year: int | None = None
    summary: str | None = None
    runtime: str | None = Field(default=None, max_length=64)
    opening_date: date | None = None
    list_price: float | None = None
    views: int | None = None
    image_url: str | None = None
    wiki_article: str | None = None
    main_subject: str | None = None
    gross: str | None = None
    budget: str | None = None
    genre_ids: list[str] = Field(default_factory=list)
    cast: list[CastLine] = Field(default_factory=list)
    crew: list[dict[str, Any]] = Field(default_factory=list)
    studio: dict[str, Any] | None = None
    awards: list[dict[str, Any]] = Field(default_factory=list)
    nominations: list[dict[str, Any]] = Field(default_factory=list)


class MovieUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=512)
    sku: str | None = None
    year: int | None = None
    summary: str | None = None
    runtime: str | None = None
    opening_date: date | None = None
    list_price: float | None = None
    views: int | None = None
    image_url: str | None = None
    wiki_article: str | None = None
    main_subject: str | None = None
    gross: str | None = None
    budget: str | None = None
    genre_ids: list[str] | None = None
    cast: list[CastLine] | None = None
    crew: list[dict[str, Any]] | None = None
    studio: dict[str, Any] | None = None
    awards: list[dict[str, Any]] | None = None
    nominations: list[dict[str, Any]] | None = None


class GenreResolved(BaseModel):
    id: str
    name: str


class CastResolved(BaseModel):
    actor_id: str
    actor_name: str
    role: str


class MovieOut(BaseModel):
    id: str
    legacy_movie_id: int | None = None
    title: str
    sku: str | None = None
    year: int | None = None
    summary: str | None = None
    runtime: str | None = None
    opening_date: datetime | date | None = None
    list_price: float | None = None
    views: int | None = None
    image_url: str | None = None
    wiki_article: str | None = None
    main_subject: str | None = None
    gross: str | None = None
    budget: str | None = None
    genre_ids: list[str] = Field(default_factory=list)
    genres: list[GenreResolved] = Field(default_factory=list)
    cast: list[CastResolved] = Field(default_factory=list)
    crew: list[dict[str, Any]] = Field(default_factory=list)
    studio: dict[str, Any] | None = None
    awards: list[dict[str, Any]] = Field(default_factory=list)
    nominations: list[dict[str, Any]] = Field(default_factory=list)


class ActorOut(BaseModel):
    id: str
    name: str
