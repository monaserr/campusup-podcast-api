from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.common import Page
from app.schemas.favourite import FavouriteOut, QueueItemOut
from app.services import favourite_service

router = APIRouter(tags=["Favourites & Queue"])


@router.get("/favourites", response_model=Page[FavouriteOut])
def list_favourites(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    items, total = favourite_service.list_favourites(db, current_user, page, page_size)
    return Page.build(
        [FavouriteOut.model_validate(i) for i in items], total, page, page_size
    )


@router.post(
    "/favourites/{episode_id}",
    response_model=FavouriteOut,
    status_code=status.HTTP_201_CREATED,
)
def add_favourite(
    episode_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return favourite_service.add_favourite(db, current_user, episode_id)


@router.delete("/favourites/{episode_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_favourite(
    episode_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    favourite_service.remove_favourite(db, current_user, episode_id)


@router.get("/queue", response_model=Page[QueueItemOut])
def list_queue(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    items, total = favourite_service.list_queue(db, current_user, page, page_size)
    return Page.build(
        [QueueItemOut.model_validate(i) for i in items], total, page, page_size
    )


@router.post(
    "/queue/{episode_id}",
    response_model=QueueItemOut,
    status_code=status.HTTP_201_CREATED,
)
def add_to_queue(
    episode_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return favourite_service.add_to_queue(db, current_user, episode_id)


@router.delete("/queue/{episode_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_from_queue(
    episode_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    favourite_service.remove_from_queue(db, current_user, episode_id)
