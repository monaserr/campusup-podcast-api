from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.episode import EpisodeOut


class FavouriteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    episode_id: int
    episode: EpisodeOut
    created_at: datetime


class QueueItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    episode_id: int
    position: int
    episode: EpisodeOut
    created_at: datetime
