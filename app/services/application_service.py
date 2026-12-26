from typing import Any, Optional, cast

from sqlalchemy.orm import Session

from app.models.application import Application as JobApplication

ALLOWED_STATUSES = {
    "applied": "Applied",
    "interview": "Interview",
    "interviewing": "Interview",
    "offer": "Offer",
    "rejected": "Rejected",
}


def _normalize_status(status: Optional[str], default: str = "Applied") -> str:
    raw = default if status is None else str(status).strip()
    if not raw:
        raw = default
    normalized = ALLOWED_STATUSES.get(raw.lower())
    if not normalized:
        raise ValueError("Invalid application status.")
    return normalized


class ApplicationService:
    def create_application(
        self,
        db: Session,
        user_id: int,
        company_name: str,
        job_title: str,
        job_location: Optional[str] = None,
        job_url: Optional[str] = None,
        status: str = "Applied",
        notes: Optional[str] = None,
        **extra: Any,
    ) -> JobApplication:
        normalized_status = _normalize_status(status, default="Applied")

        record = JobApplication(
            user_id=user_id,
            company_name=company_name.strip(),
            job_title=job_title.strip(),
            job_location=(
                job_location.strip()
                if isinstance(job_location, str) and job_location.strip()
                else None
            ),
            job_url=(
                job_url.strip()
                if isinstance(job_url, str) and job_url.strip()
                else None
            ),
            status=normalized_status,
            notes=notes,
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return record

    def get_user_applications(self, db: Session, user_id: int) -> list[JobApplication]:
        return (
            db.query(JobApplication)
            .filter(JobApplication.user_id == user_id)
            .order_by(JobApplication.id.desc())
            .all()
        )

    def update_application(
        self,
        db: Session,
        application_id: int,
        user_id: int,
        updates: dict[str, Any],
    ) -> Optional[JobApplication]:
        record = (
            db.query(JobApplication)
            .filter(JobApplication.id == application_id, JobApplication.user_id == user_id)
            .first()
        )
        if record is None:
            return None

        raw_status = cast(Optional[str], getattr(record, "status", None))
        current_status = (
            raw_status.strip()
            if isinstance(raw_status, str) and raw_status.strip()
            else "Applied"
        )
        allowed_fields = {
            "company_name",
            "job_title",
            "job_location",
            "job_url",
            "status",
            "notes",
        }

        for key, value in updates.items():
            if key not in allowed_fields:
                continue
            if key == "status":
                value = _normalize_status(value, default=current_status)
            elif isinstance(value, str):
                value = value.strip() or None
            setattr(record, key, value)

        db.commit()
        db.refresh(record)
        return record

    def delete_application(self, db: Session, application_id: int, user_id: int) -> bool:
        record = (
            db.query(JobApplication)
            .filter(JobApplication.id == application_id, JobApplication.user_id == user_id)
            .first()
        )
        if record is None:
            return False

        db.delete(record)
        db.commit()
        return True


application_service = ApplicationService()
