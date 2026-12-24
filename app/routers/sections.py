from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.deps import require_admin
from app.db.session import get_db
from app.models.episode import Episode
from app.models.section import Section
from app.models.user import User
from app.schemas.common import Page
from app.schemas.section import SectionCreate, SectionOut, SectionUpdate

router = APIRouter(prefix="/sections", tags=["Sections"])


@router.get("", response_model=Page[SectionOut])
def list_sections(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    total = db.scalar(select(func.count(Section.id))) or 0
    items = list(
        db.scalars(
            select(Section)
            .order_by(Section.name.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    )
    return Page.build([SectionOut.model_validate(i) for i in items], total, page, page_size)


@router.get("/{section_id}", response_model=SectionOut)
def get_section(section_id: int, db: Session = Depends(get_db)):
    section = db.get(Section, section_id)
    if not section:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Section not found")
    return section


@router.post("", response_model=SectionOut, status_code=status.HTTP_201_CREATED)
def create_section(
    payload: SectionCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    if db.scalar(select(Section).where(Section.slug == payload.slug)):
        raise HTTPException(status.HTTP_409_CONFLICT, "Section slug already exists")
    if db.scalar(select(Section).where(Section.name == payload.name)):
        raise HTTPException(status.HTTP_409_CONFLICT, "Section name already exists")
    section = Section(**payload.model_dump())
    db.add(section)
    db.commit()
    db.refresh(section)
    return section


@router.put("/{section_id}", response_model=SectionOut)
def update_section(
    section_id: int,
    payload: SectionUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    section = db.get(Section, section_id)
    if not section:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Section not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(section, field, value)
    db.commit()
    db.refresh(section)
    return section


@router.delete("/{section_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_section(
    section_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    section = db.get(Section, section_id)
    if not section:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Section not found")
    if db.scalar(select(func.count(Episode.id)).where(Episode.section_id == section_id)):
        raise HTTPException(
            status.HTTP_409_CONFLICT, "Section still has episodes; move or delete them first"
        )
    db.delete(section)
    db.commit()
