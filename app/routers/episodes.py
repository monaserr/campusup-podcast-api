from typing import Literal

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.deps import require_admin
from app.db.session import get_db
from app.models.user import User
from app.schemas.common import Page
from app.schemas.episode import EpisodeCreate, EpisodeOut, EpisodeUpdate
from app.services import episode_service

router = APIRouter(prefix="/episodes", tags=["Episodes"])

SortOption = Literal["newest", "oldest", "title", "duration_asc", "duration_desc", "popular"]


@router.get("", response_model=Page[EpisodeOut])
def list_episodes(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    q: str | None = Query(None, description="Search title, description or host"),
    section_id: int | None = None,
    section_slug: str | None = None,
    sort: SortOption = "newest",
    db: Session = Depends(get_db),
):
    items, total = episode_service.list_episodes(
        db, page=page, page_size=page_size, q=q,
        section_id=section_id, section_slug=section_slug, sort=sort,
    )
    return Page.build([EpisodeOut.model_validate(i) for i in items], total, page, page_size)


@router.get("/{episode_id}", response_model=EpisodeOut)
def get_episode(episode_id: int, db: Session = Depends(get_db)):
    return episode_service.get_episode(db, episode_id)


@router.post("", response_model=EpisodeOut, status_code=status.HTTP_201_CREATED)
def create_episode(
    payload: EpisodeCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    return episode_service.create_episode(db, payload)


@router.put("/{episode_id}", response_model=EpisodeOut)
def update_episode(
    episode_id: int,
    payload: EpisodeUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    return episode_service.update_episode(db, episode_id, payload)


@router.delete("/{episode_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_episode(
    episode_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    episode_service.delete_episode(db, episode_id)
