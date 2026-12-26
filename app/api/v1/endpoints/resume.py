from pathlib import Path
import re
import uuid

from fastapi import APIRouter, File, HTTPException, UploadFile, status

router = APIRouter(prefix="/resume", tags=["Resume"])

UPLOAD_DIR = Path("uploads")
ALLOWED_EXTENSIONS = {".pdf", ".doc", ".docx"}


def _safe_name(filename: str | None) -> str:
    base = Path(filename or "resume.pdf").name
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", base)
    return cleaned or "resume.pdf"


def _resolve_upload_path(filename: str) -> Path:
    safe = _safe_name(filename)
    upload_root = UPLOAD_DIR.resolve()
    candidate = (upload_root / safe).resolve()
    if upload_root not in candidate.parents:
        raise HTTPException(status_code=400, detail="Invalid filename")
    return candidate


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_resume(file: UploadFile = File(...)):
    safe_original = _safe_name(file.filename)
    ext = Path(safe_original).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Allowed: PDF, DOC, DOCX",
        )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    stored_filename = f"{uuid.uuid4().hex[:12]}_{safe_original}"
    target_path = UPLOAD_DIR / stored_filename

    content = await file.read()
    target_path.write_bytes(content)

    return {
        "status": "uploaded",
        "original_filename": safe_original,
        "filename": stored_filename,
        "stored_filename": stored_filename,
    }


@router.post("/analyze/{filename}")
async def analyze_resume(filename: str):
    file_path = _resolve_upload_path(filename)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Resume not found.")

    # Apna existing resume_agent / parser yahan call kar sakte ho
    return {
        "filename": file_path.name,
        "size_bytes": file_path.stat().st_size,
        "analysis": {
            "resume_score": 80,
            "skills": ["Python", "FastAPI", "LangChain", "RAG"],
            "ats_compatibility": "Good structure; connect your resume_agent here for full LLM output.",
            "improvement_suggestions": [
                "Add quantified impact metrics to projects.",
                "Highlight deployment and evaluation details.",
            ],
        },
    }
