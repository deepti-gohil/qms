import uuid
from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from modules.evidence.schemas import EvidenceFileOut


class SopCreate(BaseModel):
    title: str | None = None
    code: str | None = None
    version: str | None = None
    effective_date: date | None = None
    status: str = "draft"


class SopOut(BaseModel):
    id: uuid.UUID
    title: str | None = None
    code: str | None = None
    version: str | None = None
    effective_date: date | None = None
    status: str
    evidence_file_id: uuid.UUID
    current_revision_id: uuid.UUID | None = None
    uploaded_at: datetime
    evidence_file: EvidenceFileOut

    model_config = ConfigDict(from_attributes=True)


class SopRevisionOut(BaseModel):
    id: uuid.UUID
    sop_id: uuid.UUID
    rev_code: str
    status: str
    effective_date: date | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SopIngestionOut(BaseModel):
    id: uuid.UUID
    sop_id: uuid.UUID
    revision_id: uuid.UUID | None = None

    status: str
    extractor: str = "pdf_text_v1"

    raw_json: dict[str, Any] = Field(default_factory=dict)
    raw_sha256: str | None = None
    error: str | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


SourceType = Literal["ai", "ai_edited", "human"]


class SopStepOut(BaseModel):
    id: uuid.UUID
    sop_id: uuid.UUID
    ingestion_id: uuid.UUID
    draft_id: uuid.UUID | None = None
    step_no: int
    title: str | None = None
    instruction: str
    critical: bool
    source_ref: str | None = None
    min_inputs: dict[str, Any] | None = None
    source_type: SourceType

    model_config = ConfigDict(from_attributes=True)


class SopRuleOut(BaseModel):
    id: uuid.UUID
    sop_id: uuid.UUID
    ingestion_id: uuid.UUID
    draft_id: uuid.UUID | None = None
    rule_no: int
    rule_text: str
    rule_json: dict[str, Any] | None = None
    severity: str | None = None
    source_ref: str | None = None
    confidence: float | None = None
    source_span: dict[str, Any] | None = None
    source_type: SourceType

    model_config = ConfigDict(from_attributes=True)


class SopIngestionDraftOut(BaseModel):
    id: uuid.UUID
    ingestion_id: uuid.UUID
    status: str
    draft_json: dict[str, Any]
    ai_raw_json: dict[str, Any] | None = None
    agent_version: str | None = None
    model_name: str | None = None
    prompt_hash: str | None = None
    temperature: float | None = None
    created_by_user_id: uuid.UUID | None = None
    approved_by_user_id: uuid.UUID | None = None
    approved_at: datetime | None = None
    notes: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SopIngestionEventOut(BaseModel):
    id: uuid.UUID
    ingestion_id: uuid.UUID
    event_type: str
    payload: dict[str, Any] | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class SopRevisionWithEvidenceOut(BaseModel):
    id: uuid.UUID
    sop_id: uuid.UUID
    rev_code: str
    effective_date: date | None
    status: str
    created_at: datetime
    updated_at: datetime

    # from latest ingestion for this revision
    evidence_file_id: uuid.UUID | None
    latest_ingestion_status: str | None
    latest_ingestion_id: uuid.UUID | None

    model_config = ConfigDict(from_attributes=True)
