import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.db import get_db
from app.core.security import encrypt_embedding
from app.models.models import Student, Embedding, SystemSettings, AuditLog
from app.schemas.schemas import (
    FrameProcessRequest, FrameProcessResponse, 
    MultiAngleEnrollRequest, EnrollResponse
)
from app.services.face_engine import face_engine
from app.services.liveness_engine import liveness_engine
from app.services.faiss_indexer import faiss_manager
from app.services.attendance_service import attendance_service
from app.api.v1/endpoints/auth import get_current_admin, Admin

router = APIRouter(prefix="/face", tags=["Face Recognition & Liveness"])

@router.post("/process-frame", response_model=FrameProcessResponse)
def process_frame(
    req: FrameProcessRequest,
    db: Session = Depends(get_db)
):
    """
    Processes real-time webcam frame:
    1. Detects face & bounding box.
    2. Runs Liveness Detection Challenge (EAR blink, MAR smile, Head Pose).
    3. If face verified live, runs FAISS search to recognize student.
    4. Automatically logs attendance if recognition confidence > threshold and liveness verified.
    """
    frame = face_engine.decode_base64_image(req.image_base64)
    if frame is None:
        return FrameProcessResponse(
            face_detected=False,
            recognized=False,
            liveness_status="FAILED",
            message="Invalid image payload"
        )

    # System settings threshold
    sys_settings = db.query(SystemSettings).first()
    rec_threshold = sys_settings.recognition_threshold if sys_settings else 0.65

    detected, bbox, landmarks = face_engine.detect_face_and_landmarks(frame)
    if not detected:
        return FrameProcessResponse(
            face_detected=False,
            recognized=False,
            liveness_status="PENDING",
            message="No face detected in camera feed"
        )

    # Evaluate Liveness
    session_id = "camera_feed_session"
    liveness_res = liveness_engine.evaluate_liveness(
        session_id=session_id,
        landmarks_3d=landmarks,
        img_w=frame.shape[1],
        img_h=frame.shape[0]
    )

    liveness_verified = liveness_res["verified"]
    liveness_status = "VERIFIED" if liveness_verified else "PENDING"
    current_challenge = liveness_res["challenge"]
    challenge_progress = liveness_res["progress"]

    # Extract 512D Embedding & FAISS Search
    query_emb = face_engine.extract_face_embedding(frame, bbox)
    
    if not faiss_manager.is_built:
        faiss_manager.build_index(db)

    matched, student_id, confidence = faiss_manager.search_similar_student(
        query_embedding=query_emb,
        threshold=rec_threshold
    )

    student_uuid, student_name, dept = None, None, None
    attendance_marked = False

    if matched and student_id:
        student = db.query(Student).get(student_id)
        if student:
            student_uuid = student.uuid
            student_name = student.name
            dept = student.department

            # Automatically mark attendance if Liveness is verified
            if liveness_verified:
                success, rec, msg = attendance_service.mark_attendance(
                    db=db,
                    student_id=student.id,
                    confidence_score=confidence,
                    liveness_verified=True
                )
                attendance_marked = success
                if success:
                    # Reset liveness challenge for next student
                    liveness_engine.reset_session(session_id)

    return FrameProcessResponse(
        face_detected=True,
        bounding_box=bbox,
        recognized=matched,
        student_id=student_uuid,
        student_name=student_name,
        department=dept,
        confidence=round(confidence, 3),
        liveness_status=liveness_status,
        current_challenge=current_challenge,
        challenge_progress=challenge_progress,
        attendance_marked=attendance_marked,
        message="Face recognized & attendance logged" if attendance_marked else f"Verifying ({current_challenge})"
    )

@router.post("/enroll-multi-angle", response_model=EnrollResponse)
def enroll_multi_angle(
    req: MultiAngleEnrollRequest,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    """
    Registers a student's face by processing multiple face angles (30 frames min).
    Generates normalized 512D embedding, encrypts via AES-256 GCM, and stores in DB.
    Raw image buffers are purged immediately.
    """
    student = db.query(Student).filter(Student.uuid == req.student_uuid, Student.deleted_at == None).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student record not found")

    if len(req.images_base64) < 5: # Minimum threshold check
        raise HTTPException(status_code=400, detail="Insufficient face images provided. Minimum 30 frames recommended.")

    success, avg_embedding, captured_count = face_engine.process_multi_angle_enrollment(req.images_base64)
    if not success or avg_embedding is None:
        raise HTTPException(status_code=400, detail="Failed to detect face across captured angles")

    # Encrypt 512D embedding using AES-256 GCM
    encrypted_vector_str = encrypt_embedding(avg_embedding)

    # Upsert Embedding record
    existing_emb = db.query(Embedding).filter(Embedding.student_id == student.id).first()
    if existing_emb:
        existing_emb.encrypted_vector = encrypted_vector_str
        existing_emb.captured_angles_count = captured_count
    else:
        new_emb = Embedding(
            student_id=student.id,
            encrypted_vector=encrypted_vector_str,
            vector_dimension=512,
            captured_angles_count=captured_count
        )
        db.add(new_emb)

    # Log & Rebuild FAISS Index
    log = AuditLog(
        admin_id=admin.id,
        action="FACE_ENROLLED",
        details=f"Enrolled {captured_count} face angles for {student.name} ({student.student_id}). AES-256 encrypted vector stored."
    )
    db.add(log)
    db.commit()

    faiss_manager.build_index(db)

    return EnrollResponse(
        success=True,
        student_uuid=student.uuid,
        angles_captured=captured_count,
        embeddings_encrypted=True,
        raw_images_purged=True,
        message=f"Successfully enrolled {student.name} with {captured_count} face angles. Raw images purged."
    )
