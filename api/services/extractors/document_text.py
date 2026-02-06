import io
import os
from pathlib import Path
from modules.evidence.models import EvidenceFile
from storage.local_fs import LocalFSStorage


class UnsupportedDocumentType(Exception):
    pass


_PDF_MIME = "application/pdf"
_DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
_DOC_MIME = "application/msword"


def _detect_type(mime_type: str | None, filename: str | None) -> str:
    mime = (mime_type or "").lower().strip()
    suffix = Path(filename or "").suffix.lower()

    if mime == _DOC_MIME or suffix == ".doc":
        raise UnsupportedDocumentType(".doc not supported yet. Please upload DOCX or PDF.")
    if mime == _PDF_MIME or suffix == ".pdf":
        return "pdf"
    if mime == _DOCX_MIME or suffix == ".docx":
        return "docx"

    raise UnsupportedDocumentType("Unsupported document type.")


def _extract_pdf_text(pdf_bytes: bytes) -> tuple[str, str]:
    try:
        import fitz
    except Exception:
        fitz = None

    if fitz is not None:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        texts = [page.get_text() or "" for page in doc]
        return "\n".join(texts), "pymupdf"

    try:
        import pdfplumber
    except Exception:
        pdfplumber = None

    if pdfplumber is not None:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            texts = [(page.extract_text() or "") for page in pdf.pages]
        return "\n".join(texts), "pdfplumber"

    raise UnsupportedDocumentType("No PDF extractor installed")


def _extract_docx_text(docx_bytes: bytes) -> tuple[str, str]:
    try:
        import docx
    except Exception as exc:
        raise UnsupportedDocumentType("python-docx not installed") from exc

    document = docx.Document(io.BytesIO(docx_bytes))
    texts = [para.text for para in document.paragraphs]
    return "\n".join(texts), "python-docx"


def extract_text_from_evidence_file(db, evidence_file_id) -> dict:
    record = db.get(EvidenceFile, evidence_file_id)
    if not record:
        raise ValueError("Evidence file not found.")

    storage_root = os.getenv("EVIDENCE_STORAGE_DIR", "./data/evidence")
    storage = LocalFSStorage(storage_root)
    with storage.open(record.storage_key) as handle:
        file_bytes = handle.read()

    detected_type = _detect_type(record.mime_type, record.file_name)
    if detected_type == "pdf":
        text, extractor = _extract_pdf_text(file_bytes)
    elif detected_type == "docx":
        text, extractor = _extract_docx_text(file_bytes)
    else:
        raise UnsupportedDocumentType("Unsupported document type.")

    return {
        "text": text,
        "detected_type": detected_type,
        "extractor": extractor,
        "text_length": len(text),
    }
