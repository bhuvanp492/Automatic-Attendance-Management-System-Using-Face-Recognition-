from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.db import get_db
from app.models.models import SystemSettings, AuditLog
from app.schemas.schemas import SettingsUpdate, SettingsResponse
from app.api.v1/endpoints/auth import get_current_admin, Admin
from app.services.faiss_indexer import faiss_manager

router = APIRouter(prefix="/settings", tags=["Settings"])

@router.get("", response_model=SettingsResponse)
def get_system_settings(
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    settings = db.query(SystemSettings).first()
    if not settings:
        settings = SystemSettings()
        db.add(settings)
        db.commit()
        db.refresh(settings)

    return SettingsResponse(
        camera_id=settings.camera_id,
        recognition_threshold=settings.recognition_threshold,
        liveness_ear_threshold=settings.liveness_ear_threshold,
        liveness_mar_threshold=settings.liveness_mar_threshold,
        attendance_start_time=settings.attendance_start_time,
        attendance_end_time=settings.attendance_end_time,
        dark_mode=settings.dark_mode,
        language=settings.language
    )

@router.put("", response_model=SettingsResponse)
def update_system_settings(
    req: SettingsUpdate,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    settings = db.query(SystemSettings).first()
    if not settings:
        settings = SystemSettings()
        db.add(settings)

    update_data = req.dict(exclude_unset=True)
    for key, val in update_data.items():
        setattr(settings, key, val)

    db.commit()
    db.refresh(settings)

    # Log
    log = AuditLog(admin_id=admin.id, action="SETTINGS_UPDATED", details=f"Updated system settings: {update_data}")
    db.add(log)
    db.commit()

    return SettingsResponse(
        camera_id=settings.camera_id,
        recognition_threshold=settings.recognition_threshold,
        liveness_ear_threshold=settings.liveness_ear_threshold,
        liveness_mar_threshold=settings.liveness_mar_threshold,
        attendance_start_time=settings.attendance_start_time,
        attendance_end_time=settings.attendance_end_time,
        dark_mode=settings.dark_mode,
        language=settings.language
    )
