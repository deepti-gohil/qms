from ai.client import run_structured_prompt
from ai.schema import SOPIngestionAIOutput
from modules.sop.models import Sop, SopIngestion
from modules.sop.sop_ingestion_draft import SopIngestionDraft
from modules.sop.sop_ingestion_event import SopIngestionEvent
from services.extractors.document_text import extract_text_from_evidence_file
from sqlalchemy import select, true

def run_sop_ingestion_agent(db, ingestion_id):
    print(">>> in run_sop_ingestion_agent",ingestion_id)
    ingestion = db.get(SopIngestion, ingestion_id)
    if not ingestion:
        raise ValueError("SOP ingestion not found.")

    if not ingestion.sop_id:
        raise ValueError("SOP ingestion is missing sop_id.")

    evidence_file_id = getattr(ingestion, "evidence_file_id", None)
    if not evidence_file_id:
        sop = db.get(Sop, ingestion.sop_id)
        if not sop:
            raise ValueError("SOP not found for ingestion.")
        evidence_file_id = sop.evidence_file_id
    if not evidence_file_id:
        raise ValueError("SOP ingestion is missing evidence_file_id.")

    # # Idempotency: one draft per ingestion
    # existing = (
    #     db.query(SopIngestionDraft)
    #     .filter(SopIngestionDraft.ingestion_id == ingestion.id)
    #     .first()
    # )
    # if existing:
    #     return existing

    existing_draft = db.execute(
        select(SopIngestionDraft)
        .where(
            SopIngestionDraft.ingestion_id == ingestion.id,
            SopIngestionDraft.status != "superseded",
        )
        .order_by(SopIngestionDraft.created_at.desc())
        .with_for_update()
    ).scalar_one_or_none()

    if existing_draft:
        existing_draft.status = "superseded"
        db.add(existing_draft)
        #db.commit() 
    def record_event(event_type: str, payload: dict | None = None):
        event = SopIngestionEvent(
            ingestion_id=ingestion.id,
            event_type=event_type,
            payload=payload,
        )
        db.add(event)
        # ✅ Do NOT flush here; let caller/outer transaction flush/commit
        return event

    try:
        record_event(
            "ingestion_started",
            {
                "ingestion_id": str(ingestion.id),
                "sop_id": str(ingestion.sop_id),
                "revision_id": (
                    str(ingestion.revision_id) if ingestion.revision_id else None
                ),
                "evidence_file_id": str(evidence_file_id),
            },
        )
        print(">>> Before extract_text_from_evidence_file", evidence_file_id)
        extraction = extract_text_from_evidence_file(db, evidence_file_id)
        print(">>> After extract_text_from_evidence_file")
        record_event(
            "text_extracted",
            {
                "detected_type": extraction.get("detected_type"),
                "extractor": extraction.get("extractor"),
                "text_length": extraction.get("text_length"),
            },
        )

        print(">>> Before run_structured_prompt")
        ai_result = run_structured_prompt(
            prompt_filename="sop_ingestion_v1.yaml",
            output_model=SOPIngestionAIOutput,
            variables={
                "sop_id": str(ingestion.sop_id),
                "revision_id": (
                    str(ingestion.revision_id) if ingestion.revision_id else ""
                ),
                "ingestion_id": str(ingestion.id),
                "text": extraction.get("text") or "",
            },
        )
        ai_result = {}
        parsed = ai_result.get("parsed") or {}
        ai_raw_json = ai_result.get("ai_raw_json") or parsed
        meta = ai_result.get("meta") or {}

        record_event(
            "ai_draft_generated",
            {
                "provider": meta.get("provider"),
                "model": meta.get("model"),
                "prompt_id": meta.get("prompt_id"),
                "prompt_hash": meta.get("prompt_hash"),
                "output_model": meta.get("output_model"),
                "steps_count": len(parsed.get("steps") or []),
                "rules_count": len(parsed.get("rules") or []),
            },
        )

        draft = SopIngestionDraft(
            ingestion_id=ingestion.id,
            status="draft",
            draft_json=parsed,
            ai_raw_json=ai_raw_json,
            agent_version="sop_ingestion_agent_v1",
            model_name=meta.get("model"),
            prompt_hash=meta.get("prompt_hash"),
            temperature=meta.get("temperature"),
        )
        db.add(draft)
        db.flush()  # ✅ ok to flush to get draft.id

        record_event("draft_created", {"draft_id": str(draft.id)})

        # ✅ update ingestion status (nice for UI)
        ingestion.status = "processed"
        db.add(ingestion)

        return draft

    except Exception as exc:
        print(">>> Exception in run_sop_ingestion_agent", exc)
        # ✅ do NOT rollback here; raise and let route handle rollback + failure status
        # but we can still *stage* a failure event for the route to commit if it chooses
        record_event(
            "ingestion_failed", {"error": str(exc), "type": exc.__class__.__name__}
        )

        # mark ingestion failed (route will commit)
        ingestion.status = "failed"
        ingestion.error = str(exc)
        db.add(ingestion)

        raise
