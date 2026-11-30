from typing import Dict

from pydantic import BaseModel, Field


class AnswerSubmissionPayload(BaseModel):
    worksheet_id: str = Field(default="8f2a9", max_length=32)
    answers: Dict[str, Dict[str, str]] = Field(default_factory=dict)
    include_key: bool = Field(default=False)


class SnapshotTriggerPayload(BaseModel):
    tag: str = Field(default="admin_manual", max_length=24)
    keep_last: int = Field(default=30, ge=5, le=365)
