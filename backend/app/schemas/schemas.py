from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field

# Auth Schemas
class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str
    full_name: str
    role: str

class AdminProfile(BaseModel):
    uuid: str
    email: str
    full_name: str
    role: str
    created_at: datetime

    class Config:
        from_attributes = True

# Student Schemas
class StudentBase(BaseModel):
    student_id: str
    register_number: str
    name: str
    department: str
    year: str
    section: str
    phone: Optional[str] = None
    email: Optional[EmailStr] = None

class StudentCreate(StudentBase):
    pass

class StudentUpdate(BaseModel):
    name: Optional[str] = None
    department: Optional[str] = None
    year: Optional[str] = None
    section: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    is_active: Optional[bool] = None

class StudentResponse(StudentBase):
    id: int
    uuid: str
    is_active: bool
    has_face_enrolled: bool = False
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Enrollment & Face Schemas
class FrameProcessRequest(BaseModel):
    image_base64: str
    challenge_type: Optional[str] = None # e.g. BLINK, TURN_LEFT, TURN_RIGHT, LOOK_UP, SMILE

class FrameProcessResponse(BaseModel):
    face_detected: bool
    bounding_box: Optional[dict] = None # {x, y, width, height}
    recognized: bool
    student_id: Optional[str] = None
    student_name: Optional[str] = None
    department: Optional[str] = None
    confidence: float = 0.0
    liveness_status: str = "PENDING" # PENDING, VERIFIED, FAILED
    current_challenge: Optional[str] = None
    challenge_progress: float = 0.0
    attendance_marked: bool = False
    message: str = ""

class MultiAngleEnrollRequest(BaseModel):
    student_uuid: str
    images_base64: List[str] # List of 30 multi-angle face images

class EnrollResponse(BaseModel):
    success: bool
    student_uuid: str
    angles_captured: int
    embeddings_encrypted: bool
    raw_images_purged: bool
    message: str

# Attendance Schemas
class AttendanceLogResponse(BaseModel):
    uuid: str
    student_id: str
    student_name: str
    register_number: str
    department: str
    year: str
    section: str
    timestamp: datetime
    date: str
    status: str
    confidence_score: float
    liveness_verified: bool
    verification_method: str

    class Config:
        from_attributes = True

class AttendanceManualMark(BaseModel):
    student_uuid: str
    date: str
    status: str = "Present"

# Analytics & Dashboard Schemas
class DashboardMetrics(BaseModel):
    total_students: int
    today_attendance: int
    present_count: int
    absent_count: int
    recognition_accuracy: float
    system_status: str
    camera_status: str

class AnalyticsData(BaseModel):
    attendance_trend: List[dict] # [{date: "2026-07-20", count: 120}, ...]
    department_distribution: List[dict] # [{department: "Computer Science", present: 85, total: 100}, ...]
    gender_or_year_distribution: List[dict]
    accuracy_metrics: dict

# Settings Schemas
class SettingsUpdate(BaseModel):
    camera_id: Optional[int] = None
    recognition_threshold: Optional[float] = None
    liveness_ear_threshold: Optional[float] = None
    liveness_mar_threshold: Optional[float] = None
    attendance_start_time: Optional[str] = None
    attendance_end_time: Optional[str] = None
    dark_mode: Optional[bool] = None
    language: Optional[str] = None

class SettingsResponse(BaseModel):
    camera_id: int
    recognition_threshold: float
    liveness_ear_threshold: float
    liveness_mar_threshold: float
    attendance_start_time: str
    attendance_end_time: str
    dark_mode: bool
    language: str
