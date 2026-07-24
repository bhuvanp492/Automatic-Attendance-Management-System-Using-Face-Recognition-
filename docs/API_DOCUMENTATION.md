# API Documentation

The Automatic Attendance Management System provides RESTful APIs under `/api/v1`.

---

## Authentication Endpoints

### `POST /api/v1/auth/login`
Authenticates admin user and returns JWT bearer token.
- **Request Body**:
  ```json
  {
    "email": "admin@attendance.ai",
    "password": "admin123"
  }
  ```
- **Response**: `200 OK`
  ```json
  {
    "access_token": "eyJhbGciOi...",
    "token_type": "bearer",
    "user_id": "uuid-v4",
    "email": "admin@attendance.ai",
    "full_name": "System Administrator",
    "role": "admin"
  }
  ```

---

## Face Recognition & Enrollment Endpoints

### `POST /api/v1/face/process-frame`
Processes a base64 webcam frame for face detection, dynamic liveness challenge validation, FAISS vector search, and attendance logging.
- **Request Body**:
  ```json
  {
    "image_base64": "data:image/jpeg;base64,/9j/4AAQSkZJRg...",
    "challenge_type": "BLINK"
  }
  ```

### `POST /api/v1/face/enroll-multi-angle`
Enrolls student face using 30 multi-angle captured images. Generates 512D vector embedding, encrypts with AES-256 GCM, and purges raw frames.
- **Request Body**:
  ```json
  {
    "student_uuid": "student-uuid",
    "images_base64": ["data:image/jpeg;base64,...", "..."]
  }
  ```

---

## Attendance & Reports Endpoints

### `GET /api/v1/attendance/logs`
Retrieves daily attendance logs with filtering by department, date, or search query.

### `POST /api/v1/reports/export`
Generates downloadable attendance reports in CSV, XLSX, or PDF formats.
