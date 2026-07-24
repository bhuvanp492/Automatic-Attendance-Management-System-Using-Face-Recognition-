import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from app.core.db import Base

def generate_uuid():
    return str(uuid.uuid4())

class Admin(Base):
    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    uuid = Column(String(36), default=generate_uuid, unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(50), default="admin", nullable=False) # admin, operator, viewer
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deleted_at = Column(DateTime, nullable=True)

    logs = relationship("AuditLog", back_populates="admin")

class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    uuid = Column(String(36), default=generate_uuid, unique=True, index=True, nullable=False)
    student_id = Column(String(50), unique=True, index=True, nullable=False) # e.g. STU1001
    register_number = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    department = Column(String(100), nullable=False, index=True)
    year = Column(String(20), nullable=False) # e.g. 1st Year, 2nd Year, etc.
    section = Column(String(20), nullable=False) # A, B, C
    phone = Column(String(30), nullable=True)
    email = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deleted_at = Column(DateTime, nullable=True)

    embedding = relationship("Embedding", back_populates="student", uselist=False, cascade="all, delete-orphan")
    attendance_records = relationship("Attendance", back_populates="student", cascade="all, delete-orphan")

class Embedding(Base):
    __tablename__ = "embeddings"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    uuid = Column(String(36), default=generate_uuid, unique=True, index=True, nullable=False)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), unique=True, nullable=False)
    
    encrypted_vector = Column(Text, nullable=False) # AES-256 encrypted base64 payload
    vector_dimension = Column(Integer, default=512, nullable=False)
    captured_angles_count = Column(Integer, default=30, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deleted_at = Column(DateTime, nullable=True)

    student = relationship("Student", back_populates="embedding")

class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    uuid = Column(String(36), default=generate_uuid, unique=True, index=True, nullable=False)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    date = Column(String(10), nullable=False, index=True) # YYYY-MM-DD
    status = Column(String(20), default="Present", nullable=False) # Present, Late, Absent
    confidence_score = Column(Float, nullable=False) # Cosine similarity score e.g. 0.88
    liveness_verified = Column(Boolean, default=True, nullable=False)
    verification_method = Column(String(50), default="Face Recognition + Liveness", nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deleted_at = Column(DateTime, nullable=True)

    student = relationship("Student", back_populates="attendance_records")

class AuditLog(Base):
    __tablename__ = "logs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    uuid = Column(String(36), default=generate_uuid, unique=True, index=True, nullable=False)
    admin_id = Column(Integer, ForeignKey("admins.id", ondelete="SET NULL"), nullable=True)
    
    action = Column(String(255), nullable=False) # e.g. "STUDENT_ENROLLED", "ATTENDANCE_MARKED"
    details = Column(Text, nullable=True)
    ip_address = Column(String(50), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deleted_at = Column(DateTime, nullable=True)

    admin = relationship("Admin", back_populates="logs")

class SystemSettings(Base):
    __tablename__ = "system_settings"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    uuid = Column(String(36), default=generate_uuid, unique=True, index=True, nullable=False)
    
    camera_id = Column(Integer, default=0, nullable=False)
    recognition_threshold = Column(Float, default=0.65, nullable=False)
    liveness_ear_threshold = Column(Float, default=0.20, nullable=False)
    liveness_mar_threshold = Column(Float, default=0.50, nullable=False)
    attendance_start_time = Column(String(10), default="08:00", nullable=False)
    attendance_end_time = Column(String(10), default="17:00", nullable=False)
    dark_mode = Column(Boolean, default=False, nullable=False)
    language = Column(String(10), default="en", nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deleted_at = Column(DateTime, nullable=True)

class GeneratedReport(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    uuid = Column(String(36), default=generate_uuid, unique=True, index=True, nullable=False)
    
    title = Column(String(255), nullable=False)
    report_type = Column(String(50), nullable=False) # Daily, Department, Monthly
    file_format = Column(String(10), nullable=False) # CSV, XLSX, PDF
    file_path = Column(String(500), nullable=False)
    record_count = Column(Integer, default=0, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deleted_at = Column(DateTime, nullable=True)
