import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

import config
from db import get_db
from modules.evidence.models import EvidenceFile
from modules.evidence.schemas import EvidenceFileOut
from storage.local_fs import LocalFSStorage

router = APIRouter(prefix="/evidence-files", tags=["evidence-files"])
storage = LocalFSStorage(config.EVIDENCE_STORAGE_DIR)


@router.post("", response_model=EvidenceFileOut)
def create_evidence_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    mime_type = file.content_type or "application/octet-stream"
    stored = storage.save(file.file, file.filename, mime_type)
    record = EvidenceFile(
        file_name=stored.file_name,
        mime_type=stored.mime_type,
        storage_key=stored.storage_key,
        size_bytes=stored.size_bytes,
        checksum_sha256=stored.checksum_sha256,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("", response_model=list[EvidenceFileOut])
def list_evidence_files(limit: int = 100, db: Session = Depends(get_db)):
    limit = min(max(limit, 1), 200)
    return (
        db.query(EvidenceFile)
        .order_by(EvidenceFile.uploaded_at.desc())
        .limit(limit)
        .all()
    )


@router.get("/{evidence_id}", response_model=EvidenceFileOut)
def get_evidence_file(evidence_id: uuid.UUID, db: Session = Depends(get_db)):
    record = db.get(EvidenceFile, evidence_id)
    if not record:
        raise HTTPException(status_code=404, detail="Evidence file not found.")
    return record


@router.get("/{evidence_id}/download")
def download_evidence_file(evidence_id: uuid.UUID, db: Session = Depends(get_db)):
    record = db.get(EvidenceFile, evidence_id)
    if not record:
        raise HTTPException(status_code=404, detail="Evidence file not found.")
    handle = storage.open(record.storage_key)
    safe_name = record.file_name.replace('"', "")
    headers = {"Content-Disposition": f'attachment; filename="{safe_name}"'}
    return StreamingResponse(handle, media_type=record.mime_type, headers=headers)
