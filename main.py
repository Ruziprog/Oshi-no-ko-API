from uuid import UUID
from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from sqlalchemy import select, func
from pathlib import Path
from uuid import uuid4
import shutil
from deps import get_current_user
from sqlalchemy.orm import selectinload
from fastapi.middleware.cors import CORSMiddleware
from ai_service import generate_character_profile
from schemas import AIProfileResponse

from fastapi.security import OAuth2PasswordRequestForm
from database import SessionLocal
from security import (
    hash_password,
    verify_password,
    create_access_token,
)
from models import User, Character, Song, Idol, SongCredit, SongLyricSource
from schemas import (
    UserCreate,
    CharacterCreate,
    CharacterResponse,
    SongCreate,
    SongResponse,
    SongCreditCreate,
    SongCreditResponse,
    SongLyricSourceCreate,
    SongLyricSourceResponse,
)


app = FastAPI(title="Oshi no Ko API", description="API for Oshi no Ko", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path("uploads/avatars")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


from fastapi.staticfiles import StaticFiles

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

@app.get("/")
async def read_root():
    return {"message": "Welcome to the Oshi no Ko API!"}


from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException


@app.post("/auth/register", status_code=201)
async def register(user: UserCreate):
    hashed_password = hash_password(user.password)

    async with SessionLocal() as session:
        statement = select(User).where(
            (User.username == user.username)
            | (User.email == user.email)
        )

        result = await session.execute(statement)
        existing_user = result.scalars().first()

        if existing_user:
            if existing_user.username == user.username:
                raise HTTPException(
                    status_code=409,
                    detail="Username already registered"
                )

            if existing_user.email == user.email:
                raise HTTPException(
                    status_code=409,
                    detail="Email already registered"
                )

        new_user = User(
            username=user.username,
            email=user.email,
            password_hash=hashed_password,
            avatar_url=None
        )

        session.add(new_user)

        try:
            await session.commit()
            await session.refresh(new_user)

        except IntegrityError:
            await session.rollback()
            raise HTTPException(
                status_code=409,
                detail="Username or email already registered"
            )

        return {
            "id": new_user.id,
            "username": new_user.username,
            "email": new_user.email,
            "avatar_url": new_user.avatar_url
        }



@app.post("/auth/login")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends()
):
    async with SessionLocal() as session:
        statement = select(User).where(
            User.username == form_data.username
        )

        result = await session.execute(statement)
        db_user = result.scalar_one_or_none()

        if db_user is None or not verify_password(
            form_data.password,
            db_user.password_hash
        ):
            raise HTTPException(
                status_code=401,
                detail="Invalid username or password",
                headers={"WWW-Authenticate": "Bearer"}
            )

        access_token = create_access_token(
            db_user.username
        )

        return {
            "access_token": access_token,
            "token_type": "bearer"
        }



@app.get("/auth/me")
async def get_me(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "avatar_url": current_user.avatar_url
    }
    
    
MAX_AVATAR_SIZE = 5 * 1024 * 1024  # 5 MB

ALLOWED_IMAGES = {
    "image/jpeg": (".jpg", lambda data: data.startswith(b"\xff\xd8\xff")),
    "image/png": (
        ".png",
        lambda data: data.startswith(b"\x89PNG\r\n\x1a\n")
    ),
    "image/webp": (
        ".webp",
        lambda data: (
            data.startswith(b"RIFF") and data[8:12] == b"WEBP"
        )
    ),
}


@app.post("/users/me/avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    image_data = await file.read(MAX_AVATAR_SIZE + 1)

    if len(image_data) > MAX_AVATAR_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image is too large. Maximum size is 5 MB."
        )

    image_type = ALLOWED_IMAGES.get(file.content_type)

    if image_type is None:
        raise HTTPException(
            status_code=415,
            detail="Only JPEG, PNG and WEBP images are allowed."
        )

    extension, validator = image_type

    if not validator(image_data):
        raise HTTPException(
            status_code=415,
            detail="Invalid image file."
        )

    filename = f"{uuid4().hex}{extension}"
    file_path = UPLOAD_DIR / filename

    file_path.write_bytes(image_data)

    async with SessionLocal() as session:
        user = await session.get(User, current_user.id)

        if user is None:
            file_path.unlink(missing_ok=True)
            raise HTTPException(status_code=404, detail="User not found")

        old_avatar = user.avatar_url

        user.avatar_url = f"/uploads/avatars/{filename}"

        try:
            await session.commit()
        except Exception:
            await session.rollback()
            file_path.unlink(missing_ok=True)
            raise

        if old_avatar:
            old_filename = Path(old_avatar).name
            old_path = UPLOAD_DIR / old_filename

            if old_path.is_file():
                old_path.unlink()

        return {"avatar_url": user.avatar_url}
    

@app.delete("/users/me/avatar")
async def delete_avatar(
    current_user: User = Depends(get_current_user)
):
    async with SessionLocal() as session:
        user = await session.get(User, current_user.id)

        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        if not user.avatar_url:
            raise HTTPException(
                status_code=404,
                detail="Avatar not found"
            )

        old_filename = Path(user.avatar_url).name
        old_path = UPLOAD_DIR / old_filename

        user.avatar_url = None

        await session.commit()

        if old_path.is_file():
            old_path.unlink()

        return {"message": "Avatar deleted"}



@app.get("/characters", response_model=list[CharacterResponse])
async def get_characters():
    async with SessionLocal() as session:
        statement = select(Character).order_by(Character.display_order.asc())
        result = await session.execute(statement)
        characters = result.scalars().all()
        return characters
    
    
@app.get(
    "/characters/{character_id}",
    response_model=CharacterResponse,
    responses={404: {"description": "Dolbayob! zdes net takogo personazha!"}}
)
async def get_character(character_id: UUID):
    async with SessionLocal() as session:
        statement = select(Character).where(
            Character.id == character_id
        )

        result = await session.execute(statement)

        character = result.scalar_one_or_none()

        if character is None:
            raise HTTPException(
                status_code=404,
                detail="Character not found"
            )

        return character
    
    
@app.post(
    "/characters",
    response_model=CharacterResponse,
    status_code=201
)
async def create_character(
    character: CharacterCreate,
    current_user: User = Depends(get_current_user)
):
    async with SessionLocal() as session:
        statement = select(
            func.max(Character.display_order)
        )

        result = await session.execute(statement)
        max_order = result.scalar_one()

        new_character = Character(
            name=character.name,
            display_order=(max_order or 0) + 1,
            age=character.age,
            description=character.description,
            role=character.role,
            type="character",
            image_url=character.image_url
        )

        session.add(new_character)

        await session.commit()
        await session.refresh(new_character)

        return new_character
    
    
@app.put(
    "/characters/{character_id}",
    response_model=CharacterResponse
)
async def update_character(
    character_id: UUID,
    character_data: CharacterCreate,
    current_user: User = Depends(get_current_user)):
    async with SessionLocal() as session:
        statement = select(Character).where(
            Character.id == character_id
        )

        result = await session.execute(statement)

        character = result.scalar_one_or_none()

        if character is None:
            raise HTTPException(
                status_code=404,
                detail="Character not found"
            )

        character.name = character_data.name
        character.age = character_data.age
        character.description = character_data.description
        character.role = character_data.role
        character.image_url = character_data.image_url

        await session.commit()
        await session.refresh(character)

        return character
    
    
@app.delete("/characters/{character_id}")
async def delete_character(character_id: UUID, current_user: User = Depends(get_current_user)):
    async with SessionLocal() as session:
        statement = select(Character).where(
            Character.id == character_id
        )

        result = await session.execute(statement)

        character = result.scalar_one_or_none()

        if character is None:
            raise HTTPException(
                status_code=404,
                detail="Character not found"
            )

        await session.delete(character)
        await session.commit()

        return {
            "message": "Character deleted"
        }
        
@app.post(
    "/songs",
    response_model=SongResponse,
    status_code=201,
)
async def create_song(
    song: SongCreate,
    current_user: User = Depends(get_current_user),
):
    if len(song.idol_ids) != len(set(song.idol_ids)):
        raise HTTPException(
            status_code=422,
            detail="Duplicate idol IDs are not allowed",
        )

    async with SessionLocal() as session:
        statement = select(Idol).where(
            Idol.id.in_(song.idol_ids)
        )
        result = await session.execute(statement)
        idols = result.scalars().all()

        if len(idols) != len(song.idol_ids):
            raise HTTPException(
                status_code=404,
                detail="One or more idols not found",
            )

        statement = select(Song).where(
            Song.title == song.title
        )
        result = await session.execute(statement)

        if result.scalar_one_or_none() is not None:
            raise HTTPException(
                status_code=409,
                detail="Song title already exists",
            )

        new_song = Song(
            title=song.title,
            song_type=song.song_type,
            season=song.season,
            episode=song.episode,
            cover_url=song.cover_url,
            lyrics_original=song.lyrics_original,
            lyrics_romanized=song.lyrics_romanized,
            lyrics_translation=song.lyrics_translation,
            lyrics_source=song.lyrics_source,
            lyrics_source_url=song.lyrics_source_url,
            idols=idols,
        )
        session.add(new_song)

        try:
            await session.commit()
        except IntegrityError:
            await session.rollback()
            raise HTTPException(
                status_code=409,
                detail="Song title already exists",
            )

        await session.refresh(new_song)

        statement = (
            select(Song)
            .options(selectinload(Song.idols))
            .where(Song.id == new_song.id)
        )
        result = await session.execute(statement)
        created_song = result.scalar_one()

        return {
            "id": created_song.id,
            "title": created_song.title,
            "song_type": created_song.song_type,
            "season": created_song.season,
            "episode": created_song.episode,
            "cover_url": created_song.cover_url,
            "lyrics_original": created_song.lyrics_original,
            "lyrics_romanized": created_song.lyrics_romanized,
            "lyrics_translation": created_song.lyrics_translation,
            "lyrics_source": created_song.lyrics_source,
            "lyrics_source_url": created_song.lyrics_source_url,
            "idol_ids": [
                idol.id for idol in created_song.idols
            ],
            "idol_names": [
                idol.name for idol in created_song.idols
            ],
        }


    
@app.get(
    "/songs",
    response_model=list[SongResponse]
)
async def get_songs():
    async with SessionLocal() as session:

        statement = select(Song).options(
            selectinload(Song.idols)
        )

        result = await session.execute(statement)
        songs = result.scalars().all()

        return [
    {
        "id": song.id,
        "title": song.title,
        "song_type": song.song_type,
        "season": song.season,
        "episode": song.episode,
        "cover_url": song.cover_url,
        "lyrics_original": song.lyrics_original,
        "lyrics_romanized": song.lyrics_romanized,
        "lyrics_translation": song.lyrics_translation,
        "lyrics_source": song.lyrics_source,
        "lyrics_source_url": song.lyrics_source_url,
        "idol_ids": [
            idol.id for idol in song.idols
        ],
        "idol_names": [
            idol.name for idol in song.idols
        ]
    }
    for song in songs
]
    
    
@app.get(
    "/songs/{song_id}",
    response_model=SongResponse
)
async def get_song(song_id: UUID):
    async with SessionLocal() as session:

        statement = (
            select(Song)
            .options(selectinload(Song.idols))
            .where(Song.id == song_id)
        )

        result = await session.execute(statement)
        song = result.scalar_one_or_none()

        if song is None:
            raise HTTPException(
                status_code=404,
                detail="Song not found"
            )

        
        return {
            "id": song.id,
            "title": song.title,
            "song_type": song.song_type,
            "season": song.season,
            "episode": song.episode,
            "cover_url": song.cover_url,
            "lyrics_original": song.lyrics_original,
            "lyrics_romanized": song.lyrics_romanized,
            "lyrics_translation": song.lyrics_translation,
            "lyrics_source": song.lyrics_source,
            "lyrics_source_url": song.lyrics_source_url,
            "idol_ids": [
                idol.id for idol in song.idols
            ],
            "idol_names": [
                idol.name for idol in song.idols
            ]
        }

    
@app.get(
    "/idols/{idol_id}/songs",
    response_model=list[SongResponse]
)
async def get_idol_songs(idol_id: UUID):
    async with SessionLocal() as session:

        idol = await session.get(Idol, idol_id)

        if idol is None:
            raise HTTPException(
                status_code=404,
                detail="Idol not found"
            )

        statement = (
            select(Song)
            .join(Song.idols)
            .options(selectinload(Song.idols))
            .where(Idol.id == idol_id)
        )

        result = await session.execute(statement)
        songs = result.scalars().all()

        return [
    {
        "id": song.id,
        "title": song.title,
        "song_type": song.song_type,
        "season": song.season,
        "episode": song.episode,
        "cover_url": song.cover_url,
        "lyrics_original": song.lyrics_original,
        "lyrics_romanized": song.lyrics_romanized,
        "lyrics_translation": song.lyrics_translation,
        "lyrics_source": song.lyrics_source,
        "lyrics_source_url": song.lyrics_source_url,
        "idol_ids": [
            idol.id for idol in song.idols
        ],
        "idol_names": [
            idol.name for idol in song.idols
        ]
    }
    for song in songs
]
        
@app.get(
    "/idols/{idol_id}/songs/{song_id}",
    response_model=SongResponse
)
async def get_idol_song(
    idol_id: UUID,
    song_id: UUID
):
    async with SessionLocal() as session:

        statement = (
            select(Song)
            .join(Song.idols)
            .options(selectinload(Song.idols))
            .where(
                Song.id == song_id,
                Idol.id == idol_id
            )
        )

        result = await session.execute(statement)
        song = result.scalar_one_or_none()

        if song is None:
            raise HTTPException(
                status_code=404,
                detail="Song not found for this idol"
            )

        return {
            "id": song.id,
            "title": song.title,
            "song_type": song.song_type,
            "season": song.season,
            "episode": song.episode,
            "cover_url": song.cover_url,
            "lyrics_original": song.lyrics_original,
            "lyrics_romanized": song.lyrics_romanized,
            "lyrics_translation": song.lyrics_translation,
            "lyrics_source": song.lyrics_source,
            "lyrics_source_url": song.lyrics_source_url,
            "idol_ids": [
                idol.id for idol in song.idols
            ],
            "idol_names": [
                idol.name for idol in song.idols
            ]
        }


@app.get(
    "/songs/{song_id}/credits",
    response_model=list[SongCreditResponse]
)
async def get_song_credits(song_id: UUID):
    async with SessionLocal() as session:
        song = await session.get(Song, song_id)

        if song is None:
            raise HTTPException(
                status_code=404,
                detail="Song not found"
            )

        statement = select(SongCredit).where(
            SongCredit.song_id == song_id
        )

        result = await session.execute(statement)
        credits = result.scalars().all()

        return credits


@app.post(
    "/songs/{song_id}/credits",
    response_model=SongCreditResponse,
    status_code=201
)
async def create_song_credit(
    song_id: UUID,
    credit: SongCreditCreate,
    current_user: User = Depends(get_current_user)
):
    async with SessionLocal() as session:
        song = await session.get(Song, song_id)

        if song is None:
            raise HTTPException(
                status_code=404,
                detail="Song not found"
            )

        new_credit = SongCredit(
            song_id=song_id,
            role=credit.role,
            name=credit.name,
            credited_as=credit.credited_as
        )

        session.add(new_credit)
        await session.commit()
        await session.refresh(new_credit)

        return new_credit


@app.get(
    "/songs/{song_id}/lyric-sources",
    response_model=list[SongLyricSourceResponse]
)
async def get_song_lyric_sources(song_id: UUID):
    async with SessionLocal() as session:
        song = await session.get(Song, song_id)

        if song is None:
            raise HTTPException(
                status_code=404,
                detail="Song not found"
            )

        statement = select(SongLyricSource).where(
            SongLyricSource.song_id == song_id
        )

        result = await session.execute(statement)
        sources = result.scalars().all()

        return sources


@app.post(
    "/songs/{song_id}/lyric-sources",
    response_model=SongLyricSourceResponse,
    status_code=201
)
async def create_song_lyric_source(
    song_id: UUID,
    source: SongLyricSourceCreate,
    current_user: User = Depends(get_current_user)
):
    async with SessionLocal() as session:
        song = await session.get(Song, song_id)

        if song is None:
            raise HTTPException(
                status_code=404,
                detail="Song not found"
            )

        new_source = SongLyricSource(
            song_id=song_id,
            lyrics_type=source.lyrics_type,
            source_name=source.source_name,
            source_url=source.source_url,
            contributor=source.contributor
        )

        session.add(new_source)
        await session.commit()
        await session.refresh(new_source)

        return new_source
