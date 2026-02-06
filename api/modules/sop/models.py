import uuid

from sqlalchemy import (
    BOOLEAN,
    DATE,
    TIMESTAMP,
    CheckConstraint,
    Column,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship

from models.base import Base
from modules.sop.sop_ingestion_draft import SopIngestionDraft
from modules.sop.sop_ingestion_event import SopIngestionEvent
from modules.sop.sop_revision import SopRevision


class Sop(Base):
    __tablename__ = "sops"
    __table_args__ = (
        CheckConstraint(
            "status IN ('draft', 'active', 'retired')", name="ck_sops_status"
        ),
        Index("ix_sops_status", "status"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(Text, nullable=True)
    code = Column(Text, nullable=True)
    version = Column(Text, nullable=True)
    effective_date = Column(DATE, nullable=True)
    status = Column(Text, nullable=False, server_default=text("'draft'"))
    evidence_file_id = Column(
        UUID(as_uuid=True),
        ForeignKey("evidence_files.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    uploaded_at = Column(
        TIMESTAMP(timezone=True), nullable=False, server_default=text("now()")
    )
    current_revision_id = Column(
        UUID(as_uuid=True),
        ForeignKey("sop_revisions.id", ondelete="SET NULL"),
        nullable=True,
    )

    evidence_file = relationship("EvidenceFile", back_populates="sops")
    current_revision = relationship(
        "SopRevision", foreign_keys=[current_revision_id], uselist=False
    )
    revisions = relationship("SopRevision", back_populates="sop", foreign_keys="SopRevision.sop_id",cascade="all, delete-orphan",)


class SopIngestion(Base):
    __tablename__ = "sop_ingestions"
    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'processed', 'failed')",
            name="ck_sop_ingestions_status",
        ),
        Index("ix_sop_ingestions_sop_id", "sop_id"),
        Index("ix_sop_ingestions_status", "status"),
        Index("ix_sop_ingestions_sop_id_sha256", "sop_id", "raw_sha256"),
        Index("ix_sop_ingestions_revision_id", "revision_id"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sop_id = Column(
        UUID(as_uuid=True),
        ForeignKey("sops.id", ondelete="RESTRICT"),
        nullable=False,
    )
    revision_id = Column(
        UUID(as_uuid=True),
        ForeignKey("sop_revisions.id", ondelete="RESTRICT"),
        nullable=True,
    )
    status = Column(Text, nullable=False, server_default=text("'pending'"))
    extractor = Column(Text, nullable=False, server_default=text("'pdf_text_v1'"))
    raw_json = Column(JSONB, nullable=False)
    raw_sha256 = Column(Text, nullable=True)
    error = Column(Text, nullable=True)
    evidence_file_id = Column(UUID(as_uuid=True), nullable=True)  # minimal fix
    created_at = Column(
        TIMESTAMP(timezone=True), nullable=False, server_default=text("now()")
    )
    drafts = relationship(
        "SopIngestionDraft",
        back_populates="ingestion",
        cascade="all, delete-orphan",
    )
    events = relationship(
        "SopIngestionEvent",
        back_populates="ingestion",
        cascade="all, delete-orphan",
    )
    revision = relationship("SopRevision", back_populates="ingestions")


class SopStep(Base):
    __tablename__ = "sop_steps"
    __table_args__ = (
        UniqueConstraint(
            "ingestion_id", "step_no", name="uq_sop_steps_ingestion_step_no"
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sop_id = Column(
        UUID(as_uuid=True),
        ForeignKey("sops.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    ingestion_id = Column(
        UUID(as_uuid=True),
        ForeignKey("sop_ingestions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    step_no = Column(Integer, nullable=False)
    title = Column(Text, nullable=True)
    instruction = Column(Text, nullable=False)
    critical = Column(BOOLEAN, nullable=False, server_default=text("false"))
    source_ref = Column(Text, nullable=True)
    min_inputs = Column(JSONB, nullable=True)
    source_type = Column(Text, nullable=False, default="human")
    draft_id = Column(
        UUID(as_uuid=True),
        ForeignKey("sop_ingestion_drafts.id", ondelete="SET NULL"),
        nullable=True,
    )
    draft = relationship("SopIngestionDraft", foreign_keys=[draft_id])


class SopRule(Base):
    __tablename__ = "sop_rules"
    __table_args__ = (
        UniqueConstraint(
            "ingestion_id", "rule_no", name="uq_sop_rules_ingestion_rule_no"
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sop_id = Column(
        UUID(as_uuid=True),
        ForeignKey("sops.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    ingestion_id = Column(
        UUID(as_uuid=True),
        ForeignKey("sop_ingestions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    rule_no = Column(Integer, nullable=False)
    rule_text = Column(Text, nullable=False)
    rule_json = Column(JSONB, nullable=True)
    severity = Column(Text, nullable=True)
    source_ref = Column(Text, nullable=True)
    confidence = Column(Numeric, nullable=True)
    source_span = Column(JSONB, nullable=True)
    source_type = Column(Text, nullable=False, default="human")
    draft_id = Column(
        UUID(as_uuid=True),
        ForeignKey("sop_ingestion_drafts.id", ondelete="SET NULL"),
        nullable=True,
    )
    draft = relationship("SopIngestionDraft", foreign_keys=[draft_id])
