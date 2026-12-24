from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.submission import SubmissionStatus


class SubmissionCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    story: str = Field(min_length=20, max_length=10000)
    section_id: int | None = None


class ReviewRequest(BaseModel):
    review_note: str | None = Field(default=None, max_length=1000)


class SubmissionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    story: str
    status: SubmissionStatus
    review_note: str | None
    author_id: int
    section_id: int | None
    reviewer_id: int | None
    created_at: datetime
    reviewed_at: datetime | None
