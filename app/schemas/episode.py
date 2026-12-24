from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.section import SectionOut


class EpisodeCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    slug: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", max_length=220)
    description: str = Field(min_length=10, max_length=5000)
    host: str = Field(default="CampusUp Team", max_length=120)
    duration_seconds: int = Field(gt=0, le=60 * 60 * 6)
    audio_url: str | None = Field(default=None, max_length=500)
    image_url: str | None = Field(default=None, max_length=500)
    is_published: bool = True
    section_id: int


class EpisodeUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=200)
    description: str | None = Field(default=None, min_length=10, max_length=5000)
    host: str | None = Field(default=None, max_length=120)
    duration_seconds: int | None = Field(default=None, gt=0, le=60 * 60 * 6)
    audio_url: str | None = Field(default=None, max_length=500)
    image_url: str | None = Field(default=None, max_length=500)
    is_published: bool | None = None
    section_id: int | None = None


class EpisodeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    slug: str
    description: str
    host: str
    duration_seconds: int
    audio_url: str | None
    image_url: str | None
    is_published: bool
    play_count: int
    section_id: int
    section: SectionOut | None = None
    published_at: datetime
    created_at: datetime
    updated_at: datetime
