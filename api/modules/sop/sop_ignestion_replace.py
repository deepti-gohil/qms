from uuid import UUID
from datetime import date
from sqlalchemy.orm import Session
from sqlalchemy import select
from modules.sop.models import SopRevision, SopIngestion, SopIngestionDraft, SopIngestionEvent

def replace_file_from_ingestion_detail(
    db: Session,
    *,
    sop_id: UUID,
    new_evidence_file_id: UUID,
    notes: str | None = None,
    user_id: UUID | None = None,
    title: str | None,
    code: str | None,
    version: str | None,  # UI field (we'll use it as rev_code)
    effective_date: date | None,
    status: str,
) -> dict:
    """
    Implements your UI rule:
    - Only allowed if latest sop_ingestion_drafts.status == 'draft'
    - If revision.status == 'draft': update SAME ingestion (no new ingestion)
    - If revision.status == 'submitted': create NEW revision (+ new ingestion)
    """

    # Lock ingestion row
    ing = db.execute(
        select(SopIngestion)
        .where(SopIngestion.sop_id == sop_id , SopIngestion.status == "pending")
        .with_for_update()
    ).scalar_one_or_none()
    if not ing:
        raise ValueError("ingestion_not_found")

    # Lock revision row
    rev = db.execute(
        select(SopRevision)
        .where(SopRevision.id == ing.revision_id)
        .with_for_update()
    ).scalar_one_or_none()
    if not rev:
        raise ValueError("revision_not_found")

    # old_file_id = getattr(ing, "evidence_file_id", None)

    # # Same file protection
    # if old_file_id == new_evidence_file_id:
    #     raise ValueError("same_file")

    # =========================
    # CASE A: revision is draft → UPDATE SAME ingestion
    # =========================
    if rev.status == "draft":
        # Update revision’s working file (recommended so UI shows correct file)
        rev.evidence_file_id = new_evidence_file_id

        # Update ingestion to point to new file (in-place, as per your requirement)
        #ing.evidence_file_id = new_evidence_file_id

        # Reset ingestion outputs so re-run is clean
        ing.status = "superseded"
        
        db.add(
            SopIngestionEvent(
                ingestion_id=ing.id,
                event_type="sop_file_replaced_in_place",
                payload={
                    "sop_id": str(ing.sop_id),
                    "revision_id": str(rev.id),
                    "old_evidence_file_id": str(old_file_id) if old_file_id else None,
                    "new_evidence_file_id": str(new_evidence_file_id),
                    "notes": notes,
                    "user_id": str(user_id) if user_id else None,
                },
            )
        )

        db.commit()

        return {
            "mode": "updated_same_ingestion",
            "sop_id": rev.sop_id,
            "revision_id": rev.id,
            "ingestion_id": ing.id,
            "old_evidence_file_id": old_file_id,
            "new_evidence_file_id": new_evidence_file_id,
        }

    # =========================
    # CASE B: revision is submitted → create NEW revision
    # =========================
    if rev.status == "submitted":
        # Create a new revision (copy fields you care about)
        new_rev = SopRevision(
            sop_id=rev.sop_id,
            status="draft",
            evidence_file_id=new_evidence_file_id,
            # copy other fields if you have them: title/code/version/effective_date etc.
        )
        db.add(new_rev)
        db.flush()  # new_rev.id

        # Create new ingestion for that new revision
        new_ing = SopIngestion(
            sop_id=rev.sop_id,
            revision_id=new_rev.id,
            status="pending",
            evidence_file_id=new_evidence_file_id,
            extractor=getattr(ing, "extractor", "pdf_text_v1"),
            raw_json={},
            error=None,
            raw_sha256=None,
        )
        db.add(new_ing)
        db.flush()

        # Optionally: mark old draft row superseded (nice to avoid UI confusion)
        draft.status = "superseded"

        db.add(
            SopIngestionEvent(
                ingestion_id=new_ing.id,
                event_type="sop_file_replaced_new_revision",
                payload={
                    "sop_id": str(rev.sop_id),
                    "old_revision_id": str(rev.id),
                    "new_revision_id": str(new_rev.id),
                    "old_ingestion_id": str(ing.id),
                    "new_ingestion_id": str(new_ing.id),
                    "new_evidence_file_id": str(new_evidence_file_id),
                    "notes": notes,
                    "user_id": str(user_id) if user_id else None,
                },
            )
        )

        db.commit()

        return {
            "mode": "created_new_revision",
            "sop_id": rev.sop_id,
            "old_revision_id": rev.id,
            "new_revision_id": new_rev.id,
            "old_ingestion_id": ing.id,
            "new_ingestion_id": new_ing.id,
            "new_evidence_file_id": new_evidence_file_id,
        }

    # Other statuses: approved/rejected/withdrawn
    raise ValueError("revision_not_replaceable")
