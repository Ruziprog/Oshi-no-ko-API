from datetime import datetime
from uuid import UUID
from typing import Any
from pydantic import BaseModel, ConfigDict, Field, EmailStr


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=5, max_length=72)
    email: EmailStr


class UserLogin(BaseModel):
    username: str
    password: str


class CharacterCreate(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    age: int = Field(ge=0)
    description: str | None = Field(default=None, max_length=200)
    role: str | None = Field(default=None, max_length=50)
    image_url: str | None = Field(default=None, max_length=500)
    profile: dict[str, Any] | None = None


class CharacterResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    age: int
    description: str | None = None
    role: str | None = None
    image_url: str | None = None
    profile: dict[str, Any] | None = None

class SongCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    song_type: str = Field(min_length=1, max_length=20)
    season: int = Field(ge=1)
    episode: int | None = Field(default=None, ge=1)
    cover_url: str | None = Field(default=None, max_length=255)
    idol_ids: list[UUID] = Field(default_factory=list)
    lyrics_original: str | None = None
    lyrics_romanized: str | None = None
    lyrics_translation: str | None = None
    lyrics_source: str | None = Field(default=None, max_length=100)
    lyrics_source_url: str | None = Field(default=None, max_length=500)


class SongResponse(BaseModel):
    id: UUID
    title: str
    song_type: str
    season: int
    episode: int | None
    cover_url: str | None
    idol_ids: list[UUID]
    idol_names: list[str]
    lyrics_original: str | None = None
    lyrics_romanized: str | None = None
    lyrics_translation: str | None = None
    lyrics_source: str | None = None
    lyrics_source_url: str | None = None

class AIProfileResponse(BaseModel):
    profile: str
    

class SongCreditCreate(BaseModel):
    role: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=100)
    credited_as: str | None = Field(default=None, max_length=100)


class SongCreditResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    role: str
    name: str
    credited_as: str | None = None


class SongLyricSourceCreate(BaseModel):
    lyrics_type: str = Field(min_length=1, max_length=30)
    source_name: str = Field(min_length=1, max_length=100)
    source_url: str = Field(min_length=1, max_length=500)
    contributor: str | None = Field(default=None, max_length=100)

class SongLyricSourceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    lyrics_type: str
    source_name: str
    source_url: str
    contributor: str | None = None
    accessed_at: datetime
