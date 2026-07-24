from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.core.db import get_db
from app.services.report_service import report_service
from app.models.models import GeneratedReport
from app.api.v1/endpoints/auth import get_current_admin, Admin

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.post("/export")
def export_report(
    report_type: str = Query("Daily", description="Daily, Department, Monthly"),
    file_format: str = Query("CSV", description="CSV, XLSX, PDF"),
    department: Optional[str] = None,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    report = report_service.generate_report(
        db=db,
        report_type=report_type,
        file_format=file_format,
        department_filter=department
    )
    return {
        "message": "Report generated successfully",
        "report_id": report.uuid,
        "title": report.title,
        "file_format": report.file_format,
        "record_count": report.record_count,
        "download_url": f"/api/v1/reports/download/{report.uuid}"
    }

@router.get("/download/{report_uuid}")
def download_report_file(
    report_uuid: str,
    db: Session = Depends(get_db)
):
    report = db.query(GeneratedReport).filter(GeneratedReport.uuid == report_uuid).first()
    if not report or not os.path.exists(report.file_path):
        raise HTTPException(status_code=404, detail="Report file not found")

    media_type = "application/octet-stream"
    if report.file_format == "CSV":
        media_type = "text/csv"
    elif report.file_format in ["XLSX", "EXCEL"]:
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    elif report.file_format == "PDF":
        media_type = "application/pdf"

    return FileResponse(path=report.file_path, filename=os.path.basename(report.file_path), media_type=media_type)
