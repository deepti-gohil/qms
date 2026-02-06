import uuid

from sqlalchemy import DATE, TIMESTAMP, Column, ForeignKey, Index, Text, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from models.base import Base


class SopRevision(Base):
    __tablename__ = "sop_revisions"
    __table_args__ = (
        Index("ix_sop_revisions_sop_id", "sop_id"),
        UniqueConstraint("sop_id", "rev_code", name="uq_sop_revisions_sop_id_rev_code"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sop_id = Column(
        UUID(as_uuid=True),
        ForeignKey("sops.id", ondelete="RESTRICT"),
        nullable=False,
    )
    rev_code = Column(Text, nullable=False)
    effective_date = Column(DATE, nullable=True)
    status = Column(Text, nullable=False, server_default=text("'draft'"))
    created_at = Column(
        TIMESTAMP(timezone=True), nullable=False, server_default=text("now()")
    )
    updated_at = Column(
        TIMESTAMP(timezone=True), nullable=False, server_default=text("now()")
    )

    sop = relationship("Sop", back_populates="revisions",foreign_keys=[sop_id],)
    ingestions = relationship("SopIngestion", back_populates="revision")
