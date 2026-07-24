from typing import List, Optional
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.db import get_db
from app.models.models import Attendance, Student, AuditLog
from app.schemas.schemas import AttendanceLogResponse, AttendanceManualMark
from app.api.v1/endpoints/auth import get_current_admin, Admin

router = APIRouter(prefix="/attendance", tags=["Attendance"])

@router.get("/logs", response_model=List[AttendanceLogResponse])
def get_attendance_logs(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    department: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    query = db.query(Attendance).join(Student).filter(Attendance.deleted_at == None)
    
    if start_date:
        query = query.filter(Attendance.date >= start_date)
    if end_date:
        query = query.filter(Attendance.date <= end_date)
    if department:
        query = query.filter(Student.department == department)
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            (Student.name.ilike(search_filter)) |
            (Student.student_id.ilike(search_filter)) |
            (Student.register_number.ilike(search_filter))
        )

    records = query.order_by(Attendance.timestamp.desc()).all()

    res = []
    for r in records:
        res.append(AttendanceLogResponse(
            uuid=r.uuid,
            student_id=r.student.student_id,
            student_name=r.student.name,
            register_number=r.student.register_number,
            department=r.student.department,
            year=r.student.year,
            section=r.student.section,
            timestamp=r.timestamp,
            date=r.date,
            status=r.status,
            confidence_score=r.confidence_score,
            liveness_verified=r.liveness_verified,
            verification_method=r.verification_method
        ))
    return res

@router.post("/manual-mark", status_code=status.HTTP_200_OK)
def manual_mark_attendance(
    req: AttendanceManualMark,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    student = db.query(Student).filter(Student.uuid == req.student_uuid, Student.deleted_at == None).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    existing = db.query(Attendance).filter(
        Attendance.student_id == student.id,
        Attendance.date == req.date
    ).first()

    if existing:
        existing.status = req.status
        existing.verification_method = f"Manual Override by {admin.full_name}"
    else:
        new_record = Attendance(
            student_id=student.id,
            date=req.date,
            status=req.status,
            confidence_score=1.0,
            liveness_verified=True,
            verification_method=f"Manual Override by {admin.full_name}"
        )
        db.add(new_record)

    log = AuditLog(
        admin_id=admin.id,
        action="MANUAL_ATTENDANCE_OVERRIDE",
        details=f"Manually marked {student.name} as {req.status} for {req.date}"
    )
    db.add(log)
    db.commit()

    return {"message": f"Successfully updated attendance for {student.name}"}
