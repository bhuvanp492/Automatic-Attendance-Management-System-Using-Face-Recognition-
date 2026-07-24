import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.db import engine, Base, SessionLocal
from app.core.security import get_password_hash, encrypt_embedding
from app.models.models import Admin, Student, Embedding, SystemSettings, Attendance
from app.api.v1.router import api_router
from app.services.faiss_indexer import faiss_manager
import numpy as np

def init_db_seed():
    """
    Initializes database tables and creates default seed data (Default Admin & Sample Enrolled Students).
    """
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # Seed Default Admin if none exists
        admin = db.query(Admin).filter(Admin.email == "admin@attendance.ai").first()
        if not admin:
            admin = Admin(
                email="admin@attendance.ai",
                hashed_password=get_password_hash("admin123"),
                full_name="System Administrator",
                role="admin"
            )
            db.add(admin)

        # Seed System Settings if none exists
        sys_set = db.query(SystemSettings).first()
        if not sys_set:
            sys_set = SystemSettings(
                camera_id=0,
                recognition_threshold=0.65,
                liveness_ear_threshold=0.20,
                liveness_mar_threshold=0.50,
                attendance_start_time="08:00",
                attendance_end_time="17:00"
            )
            db.add(sys_set)

        db.commit()

        # Seed Sample Students if empty
        if db.query(Student).count() == 0:
            sample_students = [
                {
                    "student_id": "STU1001",
                    "register_number": "REG2024001",
                    "name": "Alex Johnson",
                    "department": "Computer Science",
                    "year": "3rd Year",
                    "section": "A",
                    "phone": "+1 555-0192",
                    "email": "alex.johnson@univ.edu"
                },
                {
                    "student_id": "STU1002",
                    "register_number": "REG2024002",
                    "name": "Sophia Chen",
                    "department": "Information Tech",
                    "year": "2nd Year",
                    "section": "B",
                    "phone": "+1 555-0193",
                    "email": "sophia.chen@univ.edu"
                },
                {
                    "student_id": "STU1003",
                    "register_number": "REG2024003",
                    "name": "Marcus Vance",
                    "department": "Electronics",
                    "year": "4th Year",
                    "section": "A",
                    "phone": "+1 555-0194",
                    "email": "marcus.vance@univ.edu"
                }
            ]

            for s_data in sample_students:
                s = Student(**s_data)
                db.add(s)
                db.flush()

                # Generate a sample 512D unit vector and store encrypted
                sample_vec = np.random.randn(512).astype(np.float32)
                sample_vec = sample_vec / np.linalg.norm(sample_vec)
                encrypted_str = encrypt_embedding(sample_vec)

                emb = Embedding(
                    student_id=s.id,
                    encrypted_vector=encrypted_str,
                    vector_dimension=512,
                    captured_angles_count=30
                )
                db.add(emb)

            db.commit()

        # Build FAISS vector index
        faiss_manager.build_index(db)

    finally:
        db.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db_seed()
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# CORS Setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
def root_status():
    return {
        "status": "online",
        "project": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "docs": "/docs"
    }
