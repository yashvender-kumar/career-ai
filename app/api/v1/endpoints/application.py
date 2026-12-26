from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user_id
from app.database.connection import get_db
from app.services.application_service import application_service

router = APIRouter(prefix="/applications", tags=["Application Tracker"])

STATUS_ALIASES = {
    "applied": "Applied",
    "interview": "Interview",
    "interviewing": "Interview",
    "offer": "Offer",
    "rejected": "Rejected",
}


def _normalize_status(status: Optional[str], default: Optional[str] = None) -> Optional[str]:
    if status is None:
        return default
    cleaned = status.strip().lower()
    if not cleaned:
        return default
    return STATUS_ALIASES.get(cleaned, status.strip())


# Request schemas
class ApplicationCreate(BaseModel):
    company_name: str
    job_title: str
    job_location: Optional[str] = None
    job_url: Optional[str] = None
    status: str = "Applied"
    notes: Optional[str] = None


class ApplicationUpdate(BaseModel):
    company_name: Optional[str] = None
    job_title: Optional[str] = None
    job_location: Optional[str] = None
    job_url: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None


# Response schema
class ApplicationOut(ApplicationCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    created_at: Optional[datetime] = None


# 1. Nayi application add karo
@router.post("/", response_model=ApplicationOut, status_code=201)
def create(
    data: ApplicationCreate,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    payload = data.model_dump()
    payload["status"] = _normalize_status(payload.get("status"), default="Applied")
    try:
        return application_service.create_application(db, user_id, **payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# 2. Saari applications dekho
@router.get("/", response_model=list[ApplicationOut])
def get_all(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    return application_service.get_user_applications(db, user_id)


# 3. Application update karo
@router.put("/{application_id}", response_model=ApplicationOut)
def update(
    application_id: int,
    data: ApplicationUpdate,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    updates = data.model_dump(exclude_none=True)
    if "status" in updates:
        updates["status"] = _normalize_status(updates["status"])
    try:
        result = application_service.update_application(
            db, application_id, user_id, updates
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if result is None:
        raise HTTPException(status_code=404, detail="Application not found.")
    return result


# 4. Application delete karo
@router.delete("/{application_id}")
def delete(
    application_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    if not application_service.delete_application(db, application_id, user_id):
        raise HTTPException(status_code=404, detail="Application not found.")
    return {"success": True, "message": "Application deleted."}
