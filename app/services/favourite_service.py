from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.episode import Episode
from app.models.favourite import Favourite, QueueItem
from app.models.user import User


def _published_episode(db: Session, episode_id: int) -> Episode:
    episode = db.get(Episode, episode_id)
    if not episode or not episode.is_published:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Episode not found")
    return episode


def list_favourites(db: Session, user: User, page: int, page_size: int):
    total = db.scalar(
        select(func.count(Favourite.id)).where(Favourite.user_id == user.id)
    ) or 0
    items = list(
        db.scalars(
            select(Favourite)
            .options(joinedload(Favourite.episode).joinedload(Episode.section))
            .where(Favourite.user_id == user.id)
            .order_by(Favourite.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).unique()
    )
    return items, total


def add_favourite(db: Session, user: User, episode_id: int) -> Favourite:
    _published_episode(db, episode_id)
    existing = db.scalar(
        select(Favourite).where(
            Favourite.user_id == user.id, Favourite.episode_id == episode_id
        )
    )
    if existing:
        raise HTTPException(status.HTTP_409_CONFLICT, "Episode is already in favourites")
    favourite = Favourite(user_id=user.id, episode_id=episode_id)
    db.add(favourite)
    db.commit()
    return db.scalar(
        select(Favourite)
        .options(joinedload(Favourite.episode).joinedload(Episode.section))
        .where(Favourite.id == favourite.id)
    )


def remove_favourite(db: Session, user: User, episode_id: int) -> None:
    favourite = db.scalar(
        select(Favourite).where(
            Favourite.user_id == user.id, Favourite.episode_id == episode_id
        )
    )
    if not favourite:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Favourite not found")
    db.delete(favourite)
    db.commit()


def list_queue(db: Session, user: User, page: int, page_size: int):
    total = db.scalar(
        select(func.count(QueueItem.id)).where(QueueItem.user_id == user.id)
    ) or 0
    items = list(
        db.scalars(
            select(QueueItem)
            .options(joinedload(QueueItem.episode).joinedload(Episode.section))
            .where(QueueItem.user_id == user.id)
            .order_by(QueueItem.position.asc(), QueueItem.created_at.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).unique()
    )
    return items, total


def add_to_queue(db: Session, user: User, episode_id: int) -> QueueItem:
    _published_episode(db, episode_id)
    existing = db.scalar(
        select(QueueItem).where(
            QueueItem.user_id == user.id, QueueItem.episode_id == episode_id
        )
    )
    if existing:
        raise HTTPException(status.HTTP_409_CONFLICT, "Episode is already in your queue")
    max_position = db.scalar(
        select(func.max(QueueItem.position)).where(QueueItem.user_id == user.id)
    )
    item = QueueItem(
        user_id=user.id,
        episode_id=episode_id,
        position=(max_position or 0) + 1,
    )
    db.add(item)
    db.commit()
    return db.scalar(
        select(QueueItem)
        .options(joinedload(QueueItem.episode).joinedload(Episode.section))
        .where(QueueItem.id == item.id)
    )


def remove_from_queue(db: Session, user: User, episode_id: int) -> None:
    item = db.scalar(
        select(QueueItem).where(
            QueueItem.user_id == user.id, QueueItem.episode_id == episode_id
        )
    )
    if not item:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Queue item not found")
    db.delete(item)
    db.commit()
