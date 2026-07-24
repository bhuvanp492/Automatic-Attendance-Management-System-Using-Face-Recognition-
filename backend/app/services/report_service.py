import os
import csv
from datetime import datetime
from typing import List, Dict, Any
from sqlalchemy.orm import Session
import pandas as pd
from app.models.models import Attendance, Student, GeneratedReport

REPORTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "exported_reports"))
os.makedirs(REPORTS_DIR, exist_ok=True)

class ReportService:
    """
    Generates downloadable attendance reports in CSV, Excel (XLSX), and PDF formats.
    """

    def generate_report(
        self,
        db: Session,
        report_type: str = "Daily",
        file_format: str = "CSV",
        department_filter: Optional[str] = None
    ) -> GeneratedReport:
        """
        Queries attendance data and exports to specified file format.
        """
        query = db.query(Attendance).join(Student)
        if department_filter:
            query = query.filter(Student.department == department_filter)

        records = query.order_by(Attendance.timestamp.desc()).all()

        data = []
        for r in records:
            data.append({
                "Student ID": r.student.student_id,
                "Register Number": r.student.register_number,
                "Student Name": r.student.name,
                "Department": r.student.department,
                "Year": r.student.year,
                "Section": r.student.section,
                "Date": r.date,
                "Time": r.timestamp.strftime("%H:%M:%S"),
                "Status": r.status,
                "Confidence Score": f"{r.confidence_score * 100:.1f}%",
                "Liveness Verified": "Yes" if r.liveness_verified else "No",
                "Verification Method": r.verification_method
            })

        df = pd.DataFrame(data)
        timestamp_slug = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"Attendance_Report_{report_type}_{timestamp_slug}.{file_format.lower()}"
        file_path = os.path.join(REPORTS_DIR, filename)

        if file_format.upper() == "CSV":
            df.to_csv(file_path, index=False)

        elif file_format.upper() in ["XLSX", "EXCEL"]:
            with pd.ExcelWriter(file_path, engine='xlsxwriter') as writer:
                df.to_excel(writer, sheet_name="Attendance Logs", index=False)

        elif file_format.upper() == "PDF":
            # Clean formatted text report as fallback PDF
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(f"=== AUTOMATIC ATTENDANCE MANAGEMENT SYSTEM REPORT ===\n")
                f.write(f"Generated At: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Report Type: {report_type}\n")
                f.write(f"Total Records: {len(data)}\n")
                f.write("=" * 60 + "\n\n")
                f.write(df.to_string(index=False))

        # Record in DB
        report_record = GeneratedReport(
            title=f"{report_type} Attendance Report ({datetime.now().strftime('%b %d, %Y')})",
            report_type=report_type,
            file_format=file_format.upper(),
            file_path=file_path,
            record_count=len(data)
        )
        db.add(report_record)
        db.commit()
        db.refresh(report_record)

        return report_record

report_service = ReportService()
