import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class EvidenceFileOut(BaseModel):
    id: uuid.UUID
    file_name: str
    mime_type: str
    storage_key: str
    size_bytes: int
    checksum_sha256: str
    uploaded_at: datetime

    model_config = ConfigDict(from_attributes=True)
