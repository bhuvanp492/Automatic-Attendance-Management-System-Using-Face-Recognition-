from typing import List, Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.db import get_db
from app.models.models import AuditLog
from app.api.v1/endpoints/auth import get_current_admin, Admin

router = APIRouter(prefix="/logs", tags=["Audit Logs"])

@router.get("")
def get_audit_logs(
    limit: int = 50,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit).all()
    res = []
    for l in logs:
        admin_email = l.admin.email if l.admin else "System"
        res.append({
            "uuid": l.uuid,
            "admin": admin_email,
            "action": l.action,
            "details": l.details,
            "ip_address": l.ip_address,
            "created_at": l.created_at
        })
    return res
