from datetime import date
import hashlib
import uuid

from io import BytesIO
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import select, true, update

import config
from db import get_db
from modules.evidence.models import EvidenceFile
from modules.sop.models import Sop, SopIngestion, SopRule, SopStep
from modules.sop.schemas import SopIngestionOut, SopOut, SopRuleOut, SopStepOut, SopRevisionOut, SopRevisionWithEvidenceOut
from modules.sop.models import SopRevision
from storage.local_fs import LocalFSStorage

from modules.sop.sop_ingestion_event import SopIngestionEvent
from modules.sop.sop_ingestion_agent import run_sop_ingestion_agent
from modules.sop.sop_ignestion_replace import replace_file_from_ingestion_detail


router = APIRouter(prefix="/sops", tags=["sops"])
storage = LocalFSStorage(config.EVIDENCE_STORAGE_DIR)

_ALLOWED_STATUS = {"draft", "active", "retired"}

@router.post("/upload", response_model=SopOut)
def upload_sop(
    file: UploadFile = File(...),
    title: str | None = Form(default=None),
    code: str | None = Form(default=None),
    version: str | None = Form(default=None),  # UI field (we'll use it as rev_code)
    effective_date: date | None = Form(default=None),
    status: str = Form(default="draft"),  # SOP legacy status (keep for now)
    db: Session = Depends(get_db),
):
    if status not in _ALLOWED_STATUS:  # draft/active/retired (Sop constraint)
        raise HTTPException(
            status_code=400,
            detail="status must be one of: draft, active, retired",
        )

    mime_type = file.content_type or "application/octet-stream"
    stored = storage.save(file.file, file.filename, mime_type)

    evidence = EvidenceFile(
        file_name=stored.file_name,
        mime_type=stored.mime_type,
        storage_key=stored.storage_key,
        size_bytes=stored.size_bytes,
        checksum_sha256=stored.checksum_sha256,
    )
    db.add(evidence)
    db.flush()

    sop = Sop(
        title=title,
        code=code,
        version=version,  # legacy (ok for now)
        effective_date=effective_date,  # legacy (ok for now)
        status=status,  # legacy (ok for now)
        evidence_file_id=evidence.id,
    )
    db.add(sop)
    db.flush()

    # Create initial revision (LOCKED requirement)
    rev = SopRevision(
        sop_id=sop.id,
        rev_code=version or "Rev 01",
        effective_date=effective_date,
        status="draft",  # always draft on upload
    )
    db.add(rev)
    db.flush()

    sop.current_revision_id = rev.id
    db.add(sop)

    with storage.open(evidence.storage_key) as handle:
        raw_bytes = handle.read()
        raw_sha256 = hashlib.sha256(raw_bytes).hexdigest()
    ingestion = SopIngestion(
        sop_id=sop.id,
        revision_id=rev.id,
        status="staged",
        extractor="pdf_text_v1",
        raw_json={"method": "route_v1"},
        raw_sha256=raw_sha256,
        evidence_file_id=evidence.id
    )
    db.add(ingestion)
    db.flush()
    #db.commit()  # ✅ commit FIRST so row is guaranteed
    db.refresh(ingestion)
    
    db.commit()
    db.refresh(sop)
    return sop

@router.post("/replace-file/{sop_id}")
async def replace_file(
    sop_id: uuid.UUID,
    file: UploadFile | None = File(default=None),
    title: str | None = Form(default=None),
    code: str | None = Form(default=None),
    version: str | None = Form(default=None),
    effective_date: date | None = Form(default=None),
    status: str = Form(default="draft"),
    notes: str | None = Form(default=None),
    db: Session = Depends(get_db),
):
    # --- Validate upload early ---
    has_file = file is not None and bool(getattr(file, "filename", None))
    if not has_file:
        raise HTTPException(status_code=400, detail="No file uploaded")

    # Read bytes ONCE
    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Empty file uploaded")

    raw_sha256 = hashlib.sha256(raw_bytes).hexdigest()
    mime_type = file.content_type or "application/octet-stream"

    try:
        # One atomic transaction
        with db.begin():
            # --- Lock SOP & validate ---
            sop = db.execute(
                select(Sop).where(Sop.id == sop_id).with_for_update()
            ).scalar_one_or_none()
            if not sop:
                raise HTTPException(status_code=404, detail="SOP not found")

            if sop.status != "draft":
                raise HTTPException(status_code=409, detail="SOP is not draft")

            # Update SOP metadata only if provided (avoid overwriting with None)
            if title is not None:
                sop.title = title
            if code is not None:
                sop.code = code
            if version is not None:
                sop.version = version
            if effective_date is not None:
                sop.effective_date = effective_date
            if status is not None:
                sop.status = status

            # --- Latest ingestion for this SOP (we'll supersede it) ---
            latest_ing = db.execute(
                select(SopIngestion)
                .where(SopIngestion.sop_id == sop_id)
                .order_by(SopIngestion.created_at.desc())
                .limit(1)
            ).scalar_one_or_none()
            if not latest_ing:
                raise HTTPException(status_code=404, detail="Ingestion not found")

            old_file_id = latest_ing.evidence_file_id

            # --- Lock revision used by latest ingestion ---
            rev = db.execute(
                select(SopRevision)
                .where(SopRevision.id == latest_ing.revision_id)
                .with_for_update()
            ).scalar_one_or_none()
            if not rev:
                raise HTTPException(status_code=404, detail="Revision not found")

            if rev.status != "draft":
                raise HTTPException(
                    status_code=409,
                    detail="Cannot replace file unless revision is draft",
                )

            # --- SAME-FILE check: if same file already uploaded for this revision, notify user ---
            existing = db.execute(
                select(SopIngestion)
                .where(
                    SopIngestion.revision_id == rev.id,
                    SopIngestion.raw_sha256 == raw_sha256,
                )
                .order_by(SopIngestion.created_at.desc())
                .limit(1)
            ).scalar_one_or_none()

            if existing:
                raise HTTPException(
                    status_code=409,
                    detail={
                        "error": "same_file",
                        "message": "This exact file is already uploaded for this revision.",
                        "sop_id": str(sop_id),
                        "revision_id": str(rev.id),
                        "existing_ingestion_id": str(existing.id),
                        "existing_evidence_file_id": str(existing.evidence_file_id)
                        if existing.evidence_file_id
                        else None,
                    },
                )

            # --- Supersede latest ingestion (lock row before mutating) ---
            latest_ing_locked = db.execute(
                select(SopIngestion)
                .where(SopIngestion.id == latest_ing.id)
                .with_for_update()
            ).scalar_one()
            latest_ing_locked.status = "superseded"

            # --- Store new evidence ---
            # storage.save expects a file-like: wrap bytes in BytesIO
            stored = storage.save(BytesIO(raw_bytes), file.filename, mime_type)

            evidence = EvidenceFile(
                file_name=stored.file_name,
                mime_type=stored.mime_type,
                storage_key=stored.storage_key,
                size_bytes=stored.size_bytes,
                checksum_sha256=stored.checksum_sha256,
            )
            db.add(evidence)
            db.flush()  # ensures evidence.id is available

            # Update SOP + revision to point to latest evidence (per your current design)
            sop.evidence_file_id = evidence.id
            rev.evidence_file_id = evidence.id

            # --- Create new ingestion ---
            ingestion = SopIngestion(
                sop_id=sop_id,
                revision_id=rev.id,
                status="staged",
                extractor="pdf_text_v1",
                raw_json={"method": "route_v1"},
                raw_sha256=raw_sha256,
                evidence_file_id=evidence.id,
            )
            db.add(ingestion)
            db.flush()  # ensures ingestion.id is available

            # --- Event trail ---
            db.add(
                SopIngestionEvent(
                    ingestion_id=ingestion.id,
                    event_type="sop_file_replaced_in_place",
                    payload={
                        "sop_id": str(sop_id),
                        "revision_id": str(rev.id),
                        "old_evidence_file_id": str(old_file_id) if old_file_id else None,
                        "new_evidence_file_id": str(evidence.id),
                        "notes": notes,
                    },
                )
            )

        # Transaction committed successfully
        return {
            "mode": "replaced",
            "sop_id": str(sop_id),
            "revision_id": str(rev.id),
            "ingestion_id": str(ingestion.id),
            "old_evidence_file_id": str(old_file_id) if old_file_id else None,
            "new_evidence_file_id": str(evidence.id),
        }

    finally:
        # Not strictly required, but harmless: reset file pointer if other code expects it
        if file is not None:
            try:
                await file.seek(0)
            except Exception:
                pass

@router.get("", response_model=list[SopOut])
def list_sops(limit: int = 100, offset: int = 0, db: Session = Depends(get_db)):
    limit = min(max(limit, 1), 200)
    offset = max(offset, 0)
    return (
        db.query(Sop)
        .options(joinedload(Sop.evidence_file))
        .order_by(Sop.uploaded_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

@router.get("/{sop_id}/revisions", response_model=list[SopRevisionWithEvidenceOut])
def sop_revisions(
    sop_id: uuid.UUID,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db),
):
    limit = min(max(limit, 1), 200)
    offset = max(offset, 0)

    latest_ing = (
        select(
            SopIngestion.id.label("latest_ingestion_id"),
            SopIngestion.evidence_file_id.label("evidence_file_id"),
            SopIngestion.status.label("latest_ingestion_status"),
        )
        .where(SopIngestion.revision_id == SopRevision.id)
        .where(SopIngestion.sop_id == sop_id)  # safety
        .where(SopIngestion.status.in_(("pending", "processed", "failed")))  # clearer than != superseded
        .order_by(SopIngestion.created_at.desc())
        .limit(1)
        .lateral()
    )

    stmt = (
        select(
            SopRevision.id.label("id"),
            SopRevision.sop_id.label("sop_id"),
            SopRevision.rev_code.label("rev_code"),
            SopRevision.effective_date.label("effective_date"),
            SopRevision.status.label("status"),
            SopRevision.created_at.label("created_at"),
            SopRevision.updated_at.label("updated_at"),
            latest_ing.c.evidence_file_id.label("evidence_file_id"),
            latest_ing.c.latest_ingestion_status.label("latest_ingestion_status"),
            latest_ing.c.latest_ingestion_id.label("latest_ingestion_id"),
        )
        .where(SopRevision.sop_id == sop_id)
        .outerjoin(latest_ing, true())
        .order_by(SopRevision.created_at.desc())
        .limit(limit)
        .offset(offset)
    )

    rows = db.execute(stmt).mappings().all()
    return [SopRevisionWithEvidenceOut(**r) for r in rows]

@router.get("/{sop_id}", response_model=SopOut)
def get_sop(sop_id: uuid.UUID, db: Session = Depends(get_db)):
    sop = (
        db.query(Sop)
        .options(joinedload(Sop.evidence_file))
        .filter(Sop.id == sop_id)
        .first()
    )
    if not sop:
        raise HTTPException(status_code=404, detail="SOP not found.")
    return sop


@router.get("/{sop_id}/download")
def download_sop(sop_id: uuid.UUID, db: Session = Depends(get_db)):
    sop = (
        db.query(Sop)
        .options(joinedload(Sop.evidence_file))
        .filter(Sop.id == sop_id)
        .first()
    )
    if not sop:
        raise HTTPException(status_code=404, detail="SOP not found.")
    record = sop.evidence_file
    handle = storage.open(record.storage_key)
    safe_name = record.file_name.replace('"', "")
    headers = {"Content-Disposition": f'attachment; filename="{safe_name}"'}
    return StreamingResponse(handle, media_type=record.mime_type, headers=headers)

@router.post("/{sop_id}/ingest", response_model=SopIngestionOut)
def ingest_sop(sop_id: uuid.UUID, db: Session = Depends(get_db)):
    sop = db.get(Sop, sop_id)
    if not sop:
        raise HTTPException(status_code=404, detail="SOP not found.")

    print(">>> INGEST ROUTE HIT", sop_id)
    print(">>> sop.current_revision_id =", sop.current_revision_id)

    if not sop.evidence_file_id:
        raise HTTPException(status_code=400, detail="SOP has no evidence_file_id.")

    evidence = db.get(EvidenceFile, sop.evidence_file_id)
    if not evidence:
        raise HTTPException(status_code=404, detail="Evidence file not found.")

    if not sop.current_revision_id:
        raise HTTPException(status_code=400, detail="SOP has no current_revision_id.")
    revision = db.get(SopRevision, sop.current_revision_id)
    if not revision:
        raise HTTPException(status_code=400, detail="Current revision not found.")
    #print(">>> sop.current_revision_id =", sop.current_revision_id)
    print(">>> evidence.storage_key =", evidence.storage_key)

    # existing = (
    #     db.query(SopIngestion)
    #     .filter(
    #         SopIngestion.revision_id == revision.id,
    #         SopIngestion.raw_sha256 == raw_sha256,
    #     )
    #     .first()
    # )
    # print(">>> existing")
    # if existing:
    #     return existing
    ingestionStaged = None
    ingestionId = None

    try:
        ingestionStaged = db.execute(
            select(SopIngestion)
            .where(
                SopIngestion.sop_id == sop_id,
                SopIngestion.status.in_(["staged", "processed"])
            )
            .order_by(SopIngestion.created_at.desc())
            .with_for_update()
        ).scalar_one_or_none()

        if not ingestionStaged:
            raise HTTPException(status_code=400, detail="No Ingestion found")

        ingestionId = ingestionStaged.id
        ingestionStaged.status = "pending"
        db.add(ingestionStaged)
        db.commit()
        db.refresh(ingestionStaged)  # refresh object, not id

        print(">>> Before run_sop_ingestion_agent")
        run_sop_ingestion_agent(db, ingestionId)

        db.commit()

        # re-load latest state (optional)
        ingestion = db.get(SopIngestion, ingestionId)
        db.refresh(ingestion)
        return ingestion

    except HTTPException:
        db.rollback()
        raise

    except Exception as exc:
        db.rollback()
        print(">>> Exception in ingestion", exc)

        # If we never got an ingestion row, we can't mark it failed
        if not ingestionId:
            raise HTTPException(status_code=500, detail=f"Ingestion failed: {exc}")

        ingestion = db.get(SopIngestion, ingestionId)
        if ingestion:
            ingestion.status = "failed"
            ingestion.error = str(exc)
            ingestion.raw_json = {**(ingestion.raw_json or {}), "error": str(exc)}
            db.add(ingestion)
            db.commit()
            db.refresh(ingestion)
            return ingestion

        raise HTTPException(status_code=500, detail=f"Ingestion failed and row missing: {exc}")


@router.get("/{sop_id}/steps", response_model=list[SopStepOut])
def list_sop_steps(sop_id: uuid.UUID, db: Session = Depends(get_db)):
    return (
        db.query(SopStep)
        .filter(SopStep.sop_id == sop_id)
        .order_by(SopStep.step_no)
        .all()
    )


@router.get("/{sop_id}/rules", response_model=list[SopRuleOut])
def list_sop_rules(sop_id: uuid.UUID, db: Session = Depends(get_db)):
    return (
        db.query(SopRule)
        .filter(SopRule.sop_id == sop_id)
        .order_by(SopRule.rule_no)
        .all()
    )


@router.get("/{sop_id}/ingestions", response_model=list[SopIngestionOut])
def list_sop_ingestions(sop_id: uuid.UUID, db: Session = Depends(get_db)):
    return (
        db.query(SopIngestion)
        .filter(SopIngestion.sop_id == sop_id)
        .order_by(SopIngestion.created_at.desc())
        .all()
    )
