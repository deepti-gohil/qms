import uuid

from sqlalchemy import BIGINT, CHAR, TIMESTAMP, Column, Text, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from models.base import Base


class EvidenceFile(Base):
    __tablename__ = "evidence_files"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    file_name = Column(Text, nullable=False)
    mime_type = Column(Text, nullable=False)
    storage_key = Column(Text, nullable=False, unique=True)
    size_bytes = Column(BIGINT, nullable=False)
    checksum_sha256 = Column(CHAR(64), nullable=False, index=True)
    uploaded_at = Column(
        TIMESTAMP(timezone=True), nullable=False, server_default=text("now()")
    )

    sops = relationship("Sop", back_populates="evidence_file")
