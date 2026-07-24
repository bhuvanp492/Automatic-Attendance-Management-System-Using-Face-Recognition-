from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.db import get_db
from app.models.models import Student, Embedding, AuditLog
from app.schemas.schemas import StudentCreate, StudentUpdate, StudentResponse
from app.api.v1.endpoints.auth import get_current_admin, Admin
from app.services.faiss_indexer import faiss_manager

router = APIRouter(prefix="/students", tags=["Students"])

@router.get("", response_model=List[StudentResponse])
def get_all_students(
    department: Optional[str] = None,
    year: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    query = db.query(Student).filter(Student.deleted_at == None)
    if department:
        query = query.filter(Student.department == department)
    if year:
        query = query.filter(Student.year == year)
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            (Student.name.ilike(search_filter)) |
            (Student.student_id.ilike(search_filter)) |
            (Student.register_number.ilike(search_filter))
        )

    students = query.order_by(Student.created_at.desc()).all()
    
    # Map has_face_enrolled flag dynamically
    res = []
    for s in students:
        s_dict = StudentResponse.from_orm(s)
        s_dict.has_face_enrolled = (s.embedding is not None)
        res.append(s_dict)

    return res

@router.post("", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
def create_student(
    req: StudentCreate,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    # Check duplicate student_id or register_number
    existing = db.query(Student).filter(
        (Student.student_id == req.student_id) | (Student.register_number == req.register_number)
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Student ID or Register Number already exists")

    student = Student(**req.dict())
    db.add(student)
    db.commit()
    db.refresh(student)

    # Log
    log = AuditLog(admin_id=admin.id, action="STUDENT_CREATED", details=f"Created student {student.name} ({student.student_id})")
    db.add(log)
    db.commit()

    res = StudentResponse.from_orm(student)
    res.has_face_enrolled = False
    return res

@router.get("/{student_uuid}", response_model=StudentResponse)
def get_student_by_uuid(
    student_uuid: str,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    student = db.query(Student).filter(Student.uuid == student_uuid, Student.deleted_at == None).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    res = StudentResponse.from_orm(student)
    res.has_face_enrolled = (student.embedding is not None)
    return res

@router.put("/{student_uuid}", response_model=StudentResponse)
def update_student(
    student_uuid: str,
    req: StudentUpdate,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    student = db.query(Student).filter(Student.uuid == student_uuid, Student.deleted_at == None).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    update_data = req.dict(exclude_unset=True)
    for key, val in update_data.items():
        setattr(student, key, val)

    db.commit()
    db.refresh(student)

    res = StudentResponse.from_orm(student)
    res.has_face_enrolled = (student.embedding is not None)
    return res

@router.delete("/{student_uuid}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(
    student_uuid: str,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    student = db.query(Student).filter(Student.uuid == student_uuid, Student.deleted_at == None).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    student.is_active = False
    db.commit()

    # Rebuild FAISS index
    faiss_manager.build_index(db)
    return None
