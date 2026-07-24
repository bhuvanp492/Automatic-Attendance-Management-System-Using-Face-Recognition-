from fastapi import APIRouter
from app.api.v1.endpoints import (
    auth, students, face_recognition, attendance, reports, analytics, settings, logs
)

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(students.router)
api_router.include_router(face_recognition.router)
api_router.include_router(attendance.router)
api_router.include_router(reports.router)
api_router.include_router(analytics.router)
api_router.include_router(settings.router)
api_router.include_router(logs.router)
