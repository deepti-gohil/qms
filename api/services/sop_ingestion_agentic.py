from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from ai.client import generate_sop_ingestion_draft
from modules.sop.models import Sop, SopIngestion
from modules.sop.sop_ingestion_draft import SopIngestionDraft
from modules.sop.sop_ingestion_event import SopIngestionEvent
from services.extractors.document_text import extract_text_from_evidence_file


# ----------------------------
# Agentic-ready (but linear) helpers
# ----------------------------

def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _set_attr_if_exists(obj: Any, attr: str, value: Any) -> bool:
    """Safely set optional columns/fields without breaking if they don't exist."""
    if hasattr(obj, attr):
        setattr(obj, attr, value)
        return True
    return False


def _get_attr(obj: Any, attr: str, default: Any = None) -> Any:
    return getattr(obj, attr, default)


def _validate_draft(parsed: dict) -> dict:
    """
    Minimal structural validation.
    Replace later with Pydantic/JSONSchema for stronger guarantees.
    """
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(parsed, dict):
        return {"ok": False, "errors": ["parsed is not a dict"], "warnings": [], "confidence": 0.0}

    steps = parsed.get("steps")
    rules = parsed.get("rules")

    if steps is None:
        warnings.append("missing 'steps' key")
        steps = []
    if rules is None:
        warnings.append("missing 'rules' key")
        rules = []

    if not isinstance(steps, list):
        errors.append("'steps' must be a list")
    if not isinstance(rules, list):
        errors.append("'rules' must be a list")

    # Simple “confidence” heuristic you can evolve later
    steps_count = len(steps) if isinstance(steps, list) else 0
    rules_count = len(rules) if isinstance(rules, list) else 0
    confidence = 0.2
    if steps_count > 0:
        confidence += 0.4
    if rules_count > 0:
        confidence += 0.4
    confidence = min(confidence, 1.0)

    ok = len(errors) == 0
    return {
        "ok": ok,
        "errors": errors,
        "warnings": warnings,
        "confidence": confidence,
        "steps_count": steps_count,
        "rules_count": rules_count,
    }


def _needs_human_review(validation: dict) -> bool:
    # Placeholder policy (keep simple now, make smarter later)
    if not validation.get("ok"):
        return True
    if (validation.get("confidence") or 0.0) < 0.6:
        return True
    return False


def _choose_prompt_version(state: dict) -> str:
    # Hook for future branching/fallback prompts. Linear now.
    return "sop_ingestion_v1"


def _choose_extraction_strategy(state: dict) -> str:
    # Hook for future branching: "pdf_text" vs "ocr" vs "hybrid". Linear now.
    return "auto"


# ----------------------------
# Agent runner (linear today, agentic-ready tomorrow)
# ----------------------------

def run_sop_ingestion_agent(db, ingestion_id):
    ingestion = db.get(SopIngestion, ingestion_id)
    if not ingestion:
        raise ValueError("SOP ingestion not found.")

    if not ingestion.sop_id:
        raise ValueError("SOP ingestion is missing sop_id.")

    # Idempotency: if you want one draft per ingestion (current behavior)
    existing = (
        db.query(SopIngestionDraft)
        .filter(SopIngestionDraft.ingestion_id == ingestion.id)
        .first()
    )
    if existing:
        return existing

    sop = db.get(Sop, ingestion.sop_id)
    if not sop:
        raise ValueError("SOP not found for ingestion.")

    evidence_file_id = _get_attr(ingestion, "evidence_file_id") or _get_attr(sop, "evidence_file_id")
    if not evidence_file_id:
        raise ValueError("SOP ingestion is missing evidence_file_id.")

    def _emit(event_type: str, payload: dict | None = None) -> SopIngestionEvent:
        event = SopIngestionEvent(
            ingestion_id=ingestion.id,
            event_type=event_type,
            payload=payload,
        )
        db.add(event)
        db.flush()
        return event

    # ---- State (persistable snapshot) ----
    # Store on ingestion if those columns exist; otherwise state still lives in events.
    attempt_no = int(_get_attr(ingestion, "run_attempts", 0) or 0) + 1
    state: dict[str, Any] = {
        "agent": "sop_ingestion_agent",
        "ingestion_id": str(ingestion.id),
        "sop_id": str(ingestion.sop_id),
        "revision_id": str(ingestion.revision_id) if ingestion.revision_id else None,
        "evidence_file_id": str(evidence_file_id),
        "attempt_no": attempt_no,
        "phase": "starting",
        "started_at": _utc_now_iso(),
        "decisions": {},
        "extraction": {},
        "ai": {},
        "validation": {},
        "result": {},
        "errors": [],
    }

    try:
        _set_attr_if_exists(ingestion, "run_attempts", attempt_no)
        _set_attr_if_exists(ingestion, "last_run_state", state)  # json/jsonb column if you have it
        db.flush()

        _emit("ingestion_started", {
            "ingestion_id": state["ingestion_id"],
            "sop_id": state["sop_id"],
            "revision_id": state["revision_id"],
            "evidence_file_id": state["evidence_file_id"],
            "attempt_no": attempt_no,
            "started_at": state["started_at"],
        })

        # ---- Extraction ----
        state["phase"] = "extracting_text"
        state["decisions"]["extraction_strategy"] = _choose_extraction_strategy(state)
        _set_attr_if_exists(ingestion, "last_run_state", state)
        db.flush()

        extraction = extract_text_from_evidence_file(db, evidence_file_id)
        state["extraction"] = {
            "detected_type": extraction.get("detected_type"),
            "extractor": extraction.get("extractor"),
            "text_length": extraction.get("text_length"),
        }

        _emit("text_extracted", {
            **state["extraction"],
            "attempt_no": attempt_no,
        })

        # ---- AI draft generation ----
        state["phase"] = "generating_draft"
        prompt_version = _choose_prompt_version(state)
        state["decisions"]["prompt_version"] = prompt_version
        _set_attr_if_exists(ingestion, "last_run_state", state)
        db.flush()

        ai_result = generate_sop_ingestion_draft(
            text=extraction["text"],
            sop_id=str(ingestion.sop_id),
            revision_id=str(ingestion.revision_id) if ingestion.revision_id else None,
            ingestion_id=str(ingestion.id),
            prompt_version=prompt_version,
        )

        parsed = ai_result.get("parsed") or (ai_result.get("ai_raw_json") or {})
        ai_raw_json = ai_result.get("ai_raw_json") or parsed
        meta = ai_result.get("meta") or {}

        validation = _validate_draft(parsed)
        needs_review = _needs_human_review(validation)

        state["ai"] = {
            "provider": meta.get("provider"),
            "model": meta.get("model"),
            "prompt_version": meta.get("prompt_version") or prompt_version,
            "prompt_hash": meta.get("prompt_hash"),
        }
        state["validation"] = {
            "ok": validation.get("ok"),
            "confidence": validation.get("confidence"),
            "errors": validation.get("errors"),
            "warnings": validation.get("warnings"),
            "steps_count": validation.get("steps_count"),
            "rules_count": validation.get("rules_count"),
            "needs_human_review": needs_review,
        }

        _emit("ai_draft_generated", {
            **state["ai"],
            "steps_count": state["validation"]["steps_count"],
            "rules_count": state["validation"]["rules_count"],
            "validation_ok": state["validation"]["ok"],
            "confidence": state["validation"]["confidence"],
            "needs_human_review": needs_review,
            "attempt_no": attempt_no,
        })

        if not validation.get("ok"):
            _emit("draft_validation_failed", {
                "errors": validation.get("errors"),
                "warnings": validation.get("warnings"),
                "attempt_no": attempt_no,
            })

        # ---- Persist draft (still linear; agentic later could retry/branch here) ----
        state["phase"] = "persisting_draft"
        _set_attr_if_exists(ingestion, "last_run_state", state)
        db.flush()

        draft_status = "needs_review" if needs_review else "draft"

        draft = SopIngestionDraft(
            ingestion_id=ingestion.id,
            status=draft_status,
            draft_json=parsed,
            ai_raw_json=ai_raw_json,
        )

        # Optional columns you may add later (safe no-op if absent)
        _set_attr_if_exists(draft, "attempt_no", attempt_no)
        _set_attr_if_exists(draft, "confidence", state["validation"]["confidence"])
        _set_attr_if_exists(draft, "validation_json", state["validation"])

        db.add(draft)
        db.flush()

        _emit("draft_created", {
            "draft_id": str(draft.id),
            "status": draft_status,
            "attempt_no": attempt_no,
        })

        state["phase"] = "completed"
        state["completed_at"] = _utc_now_iso()
        state["result"] = {"draft_id": str(draft.id), "status": draft_status}
        _set_attr_if_exists(ingestion, "last_run_state", state)
        _set_attr_if_exists(ingestion, "last_run_status", "completed")
        db.flush()

        db.commit()
        return draft

    except Exception as exc:
        # capture error in state before rollback (best-effort)
        state["phase"] = "failed"
        state["errors"].append({"type": exc.__class__.__name__, "error": str(exc), "at": _utc_now_iso()})
        try:
            _set_attr_if_exists(ingestion, "last_run_state", state)
            _set_attr_if_exists(ingestion, "last_run_status", "failed")
            db.flush()
        except Exception:
            pass

        try:
            db.rollback()
        except Exception:
            pass

        # Try to emit failure event in a clean transaction
        try:
            _emit("ingestion_failed", {
                "error": str(exc),
                "type": exc.__class__.__name__,
                "attempt_no": attempt_no,
            })
            db.commit()
        except Exception:
            try:
                db.rollback()
            except Exception:
                pass

        raise
