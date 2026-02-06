import uuid

from sqlalchemy import TIMESTAMP, Column, ForeignKey, Text, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship

from models.base import Base


class SopIngestionEvent(Base):
    __tablename__ = "sop_ingestion_events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ingestion_id = Column(
        UUID(as_uuid=True),
        ForeignKey("sop_ingestions.id", ondelete="CASCADE"),
        nullable=False,
    )
    event_type = Column(Text, nullable=False)
    payload = Column(JSONB, nullable=True)
    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))

    ingestion = relationship("SopIngestion", back_populates="events")
