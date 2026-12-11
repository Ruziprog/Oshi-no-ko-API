from sqlalchemy import String, ForeignKey, Table, Column, UniqueConstraint, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB
from uuid import UUID, uuid4
from sqlalchemy import DateTime, Text
from datetime import datetime, timezone

from sqlalchemy import UUID as SQL_UUID


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(
        SQL_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )

    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )
    
    avatar_url: Mapped[str] = mapped_column(
        String(255),
        nullable=True,
        default=None
    )


class Character(Base):
    __tablename__ = "characters"
    
    
    __table_args__ = (
    UniqueConstraint("name", name="uq_characters_name"),
)
    
    id: Mapped[UUID] = mapped_column(
        SQL_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )

    name: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )
    
    display_order: Mapped[int] = mapped_column(
    nullable=False,
    default=0
    )

    age: Mapped[int] = mapped_column(nullable=False)

    description: Mapped[str] = mapped_column(
        String(200),
        nullable=True
    )

    role: Mapped[str] = mapped_column(
        String(50),
        nullable=True
    )

    type: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    __mapper_args__ = {
        "polymorphic_on": type,
        "polymorphic_identity": "character"
    }
    
    image_url: Mapped[str] = mapped_column(
        String(255),
        nullable=True,
    )
    
    profile: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
        default=None
    )


class Idol(Character):
    __tablename__ = "idols"

    id: Mapped[UUID] = mapped_column(
        SQL_UUID(as_uuid=True),
        ForeignKey("characters.id", ondelete="CASCADE"),
        primary_key=True
    )

    songs: Mapped[list["Song"]] = relationship(
        "Song",
        secondary=lambda: song_idols,
        back_populates="idols"
    )

    __mapper_args__ = {
        "polymorphic_identity": "idol"
    }


song_idols = Table(
    "song_idols",
    Base.metadata,

    Column(
        "song_id",
        SQL_UUID(as_uuid=True),
        ForeignKey("songs.id", ondelete="CASCADE"),
        primary_key=True
    ),

    Column(
        "idol_id",
        SQL_UUID(as_uuid=True),
        ForeignKey("idols.id", ondelete="CASCADE"),
        primary_key=True
    )
)


class Song(Base):
    __tablename__ = "songs"
    
    __table_args__ = (
    UniqueConstraint("title", name="uq_songs_title"),
)

    id: Mapped[UUID] = mapped_column(
        SQL_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )

    title: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    idols: Mapped[list["Idol"]] = relationship(
        "Idol",
        secondary=song_idols,
        back_populates="songs"
    )
    
    song_type: Mapped[str] = mapped_column(
    String(20),
    nullable=False
    )

    season: Mapped[int] = mapped_column(
        nullable=False
    )

    episode: Mapped[int | None] = mapped_column(
        nullable=True
    )

    cover_url: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )
    
    lyrics_original: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    lyrics_romanized: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    lyrics_translation: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    lyrics_source: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    lyrics_source_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )
    
    credits: Mapped[list["SongCredit"]] = relationship(
    "SongCredit",
    back_populates="song",
    cascade="all, delete-orphan"
)

    lyric_sources: Mapped[list["SongLyricSource"]] = relationship(
        "SongLyricSource",
        back_populates="song",
        cascade="all, delete-orphan"
    )
    
class SongCredit(Base):
    __tablename__ = "song_credits"

    id: Mapped[UUID] = mapped_column(
        SQL_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )

    song_id: Mapped[UUID] = mapped_column(
        SQL_UUID(as_uuid=True),
        ForeignKey("songs.id", ondelete="CASCADE"),
        nullable=False
    )

    role: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    credited_as: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    song: Mapped["Song"] = relationship(
        "Song",
        back_populates="credits"
    )


class SongLyricSource(Base):
    __tablename__ = "song_lyric_sources"

    id: Mapped[UUID] = mapped_column(
        SQL_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )

    song_id: Mapped[UUID] = mapped_column(
        SQL_UUID(as_uuid=True),
        ForeignKey("songs.id", ondelete="CASCADE"),
        nullable=False
    )

    lyrics_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    source_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    source_url: Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )

    contributor: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    accessed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    song: Mapped["Song"] = relationship(
        "Song",
        back_populates="lyric_sources"
    )