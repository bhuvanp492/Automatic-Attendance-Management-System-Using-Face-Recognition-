from datetime import datetime, date
from typing import Tuple, Optional
from sqlalchemy.orm import Session
from app.models.models import Attendance, Student, AuditLog

class AttendanceService:
    """
    Manages attendance verification, deduplication rules, and audit logging.
    """

    def mark_attendance(
        self,
        db: Session,
        student_id: int,
        confidence_score: float,
        liveness_verified: bool = True,
        verification_method: str = "Face Recognition + Liveness"
    ) -> Tuple[bool, Optional[Attendance], str]:
        """
        Marks student attendance for today if not already marked within session cooldown.
        Prevents multiple attendance records per student per day.
        """
        today_str = date.today().isoformat()
        
        # Check if already marked today
        existing = db.query(Attendance).filter(
            Attendance.student_id == student_id,
            Attendance.date == today_str
        ).first()

        if existing:
            return False, existing, "Attendance already marked for today."

        # Create new attendance record
        new_record = Attendance(
            student_id=student_id,
            timestamp=datetime.utcnow(),
            date=today_str,
            status="Present",
            confidence_score=confidence_score,
            liveness_verified=liveness_verified,
            verification_method=verification_method
        )

        db.add(new_record)
        
        # Audit Log
        student = db.query(Student).get(student_id)
        student_name = student.name if student else f"ID #{student_id}"
        
        log = AuditLog(
            action="ATTENDANCE_MARKED",
            details=f"Attendance marked for {student_name} (Confidence: {confidence_score:.2f}, Liveness: {liveness_verified})"
        )
        db.add(log)
        db.commit()
        db.refresh(new_record)

        return True, new_record, "Attendance marked successfully."

attendance_service = AttendanceService()
