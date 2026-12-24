from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.section import Section
from app.models.submission import StorySubmission, SubmissionStatus
from app.models.user import User, UserRole
from app.schemas.submission import SubmissionCreate


def create_submission(db: Session, author: User, payload: SubmissionCreate) -> StorySubmission:
    if payload.section_id is not None and not db.get(Section, payload.section_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Section not found")
    submission = StorySubmission(
        title=payload.title.strip(),
        story=payload.story.strip(),
        section_id=payload.section_id,
        author_id=author.id,
        status=SubmissionStatus.pending,
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)
    return submission


def list_submissions(
    db: Session,
    *,
    page: int,
    page_size: int,
    status_filter: SubmissionStatus | None = None,
    author_id: int | None = None,
) -> tuple[list[StorySubmission], int]:
    query = select(StorySubmission)
    count_query = select(func.count(StorySubmission.id))
    if status_filter is not None:
        query = query.where(StorySubmission.status == status_filter)
        count_query = count_query.where(StorySubmission.status == status_filter)
    if author_id is not None:
        query = query.where(StorySubmission.author_id == author_id)
        count_query = count_query.where(StorySubmission.author_id == author_id)
    total = db.scalar(count_query) or 0
    items = list(
        db.scalars(
            query.order_by(StorySubmission.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    )
    return items, total


def get_submission(db: Session, submission_id: int, requester: User) -> StorySubmission:
    submission = db.get(StorySubmission, submission_id)
    if not submission:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Submission not found")
    if requester.role != UserRole.admin and submission.author_id != requester.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You can only view your own submissions")
    return submission


def review_submission(
    db: Session,
    submission_id: int,
    reviewer: User,
    decision: SubmissionStatus,
    review_note: str | None,
) -> StorySubmission:
    submission = db.get(StorySubmission, submission_id)
    if not submission:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Submission not found")
    if submission.status != SubmissionStatus.pending:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"Submission has already been {submission.status.value}",
        )
    submission.status = decision
    submission.review_note = review_note
    submission.reviewer_id = reviewer.id
    submission.reviewed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(submission)
    return submission
