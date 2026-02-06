from sqlalchemy import TIMESTAMP, Column, ForeignKey, Numeric, Text, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship

from models.base import Base


class SopIngestionDraft(Base):
    __tablename__ = "sop_ingestion_drafts"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    ingestion_id = Column(
        UUID(as_uuid=True),
        ForeignKey("sop_ingestions.id", ondelete="CASCADE"),
        nullable=False,
    )
    status = Column(Text, nullable=False)
    draft_json = Column(JSONB, nullable=False)
    ai_raw_json = Column(JSONB, nullable=True)
    agent_version = Column(Text, nullable=True)
    model_name = Column(Text, nullable=True)
    prompt_hash = Column(Text, nullable=True)
    temperature = Column(Numeric, nullable=True)
    created_by_user_id = Column(UUID(as_uuid=True), nullable=True)
    approved_by_user_id = Column(UUID(as_uuid=True), nullable=True)
    approved_at = Column(TIMESTAMP(timezone=True), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))
    updated_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))

    ingestion = relationship("SopIngestion", back_populates="drafts")
