from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, require_admin
from app.db.session import get_db
from app.models.submission import SubmissionStatus
from app.models.user import User
from app.schemas.common import Page
from app.schemas.submission import ReviewRequest, SubmissionCreate, SubmissionOut
from app.services import submission_service

router = APIRouter(prefix="/submissions", tags=["Story Submissions"])


@router.post("", response_model=SubmissionOut, status_code=status.HTTP_201_CREATED)
def create_submission(
    payload: SubmissionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return submission_service.create_submission(db, current_user, payload)


@router.get("/mine", response_model=Page[SubmissionOut])
def my_submissions(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    items, total = submission_service.list_submissions(
        db, page=page, page_size=page_size, author_id=current_user.id
    )
    return Page.build(
        [SubmissionOut.model_validate(i) for i in items], total, page, page_size
    )


@router.get("", response_model=Page[SubmissionOut])
def list_submissions(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    status_filter: SubmissionStatus | None = Query(None, alias="status"),
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    items, total = submission_service.list_submissions(
        db, page=page, page_size=page_size, status_filter=status_filter
    )
    return Page.build(
        [SubmissionOut.model_validate(i) for i in items], total, page, page_size
    )


@router.get("/{submission_id}", response_model=SubmissionOut)
def get_submission(
    submission_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return submission_service.get_submission(db, submission_id, current_user)


@router.post("/{submission_id}/approve", response_model=SubmissionOut)
def approve_submission(
    submission_id: int,
    payload: ReviewRequest = ReviewRequest(),
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    return submission_service.review_submission(
        db, submission_id, admin, SubmissionStatus.approved, payload.review_note
    )


@router.post("/{submission_id}/reject", response_model=SubmissionOut)
def reject_submission(
    submission_id: int,
    payload: ReviewRequest = ReviewRequest(),
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    return submission_service.review_submission(
        db, submission_id, admin, SubmissionStatus.rejected, payload.review_note
    )
