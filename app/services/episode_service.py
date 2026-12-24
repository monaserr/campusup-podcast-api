from fastapi import HTTPException, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.models.episode import Episode
from app.models.section import Section
from app.schemas.episode import EpisodeCreate, EpisodeUpdate

SORTS = {
    "newest": Episode.published_at.desc(),
    "oldest": Episode.published_at.asc(),
    "title": Episode.title.asc(),
    "duration_asc": Episode.duration_seconds.asc(),
    "duration_desc": Episode.duration_seconds.desc(),
    "popular": Episode.play_count.desc(),
}


def list_episodes(
    db: Session,
    *,
    page: int,
    page_size: int,
    q: str | None = None,
    section_id: int | None = None,
    section_slug: str | None = None,
    sort: str = "newest",
    include_unpublished: bool = False,
) -> tuple[list[Episode], int]:
    query = select(Episode).options(joinedload(Episode.section))
    count_query = select(func.count(Episode.id))
    if not include_unpublished:
        query = query.where(Episode.is_published.is_(True))
        count_query = count_query.where(Episode.is_published.is_(True))
    if q:
        like = f"%{q.strip()}%"
        cond = or_(
            Episode.title.ilike(like),
            Episode.description.ilike(like),
            Episode.host.ilike(like),
        )
        query = query.where(cond)
        count_query = count_query.where(cond)
    if section_id is not None:
        query = query.where(Episode.section_id == section_id)
        count_query = count_query.where(Episode.section_id == section_id)
    if section_slug:
        query = query.join(Episode.section).where(Section.slug == section_slug)
        count_query = (
            count_query.join(Section, Episode.section_id == Section.id)
            .where(Section.slug == section_slug)
        )
    total = db.scalar(count_query) or 0
    items = list(
        db.scalars(
            query.order_by(SORTS.get(sort, SORTS["newest"]))
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).unique()
    )
    return items, total


def get_episode(db: Session, episode_id: int) -> Episode:
    episode = db.scalar(
        select(Episode).options(joinedload(Episode.section)).where(Episode.id == episode_id)
    )
    if not episode:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Episode not found")
    return episode


def _check_section(db: Session, section_id: int) -> None:
    if not db.get(Section, section_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Section not found")


def create_episode(db: Session, payload: EpisodeCreate) -> Episode:
    _check_section(db, payload.section_id)
    if db.scalar(select(Episode).where(Episode.slug == payload.slug)):
        raise HTTPException(status.HTTP_409_CONFLICT, "Episode slug already exists")
    episode = Episode(**payload.model_dump())
    db.add(episode)
    db.commit()
    return get_episode(db, episode.id)


def update_episode(db: Session, episode_id: int, payload: EpisodeUpdate) -> Episode:
    episode = get_episode(db, episode_id)
    data = payload.model_dump(exclude_unset=True)
    if data.get("section_id") is not None:
        _check_section(db, data["section_id"])
    for field, value in data.items():
        setattr(episode, field, value)
    db.commit()
    return get_episode(db, episode_id)


def delete_episode(db: Session, episode_id: int) -> None:
    episode = get_episode(db, episode_id)
    db.delete(episode)
    db.commit()
