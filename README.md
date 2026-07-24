<<<<<<< HEAD
# Automatic Attendance Management System Using Face Recognition & Liveness Detection

An enterprise-grade, full-stack AI-powered Attendance Management System featuring real-time webcam face recognition, anti-spoofing dynamic liveness challenges, AES-256 encrypted vector embedding storage, and comprehensive SaaS analytics.

---

## Key Features

- **Real-Time Webcam Face Recognition**: Sub-100ms face detection & FAISS vector search.
- **Anti-Spoofing Liveness Challenge Engine**: Prevents photo and video spoofing using dynamic interactive challenges (*Blink Twice*, *Turn Head Left/Right*, *Smile*, *Look Up*) evaluated via Eye Aspect Ratio (EAR), Mouth Aspect Ratio (MAR), and 3D Head Pose SolvePnP.
- **AES-256 Encrypted Storage**: Raw face images are captured across 30 angles during enrollment, processed in memory, encrypted using AES-256 GCM, and raw image buffers are purged immediately.
- **Modern SaaS Dashboard**: Royal Blue design system built with React, TypeScript, Tailwind CSS, Framer Motion, and Chart.js.
- **Downloadable Reports**: Instant report generation in **CSV**, **Excel (.xlsx)**, and **PDF** formats.
- **Full Security**: JWT authentication, bcrypt password hashing, role-based access control, SQL injection protection, and anti-replay session deduplication.

---

## Tech Stack

### Frontend
- **Framework**: React.js (TypeScript) + Vite
- **Styling**: Tailwind CSS (Royal Blue SaaS Theme)
- **Animations**: Framer Motion
- **Charts**: Chart.js / react-chartjs-2
- **Icons**: Lucide React
- **HTTP Client**: Axios with JWT Interceptor

### Backend
- **Framework**: Python FastAPI + Uvicorn
- **ORM & DB**: SQLAlchemy 2.0 (SQLite / PostgreSQL ready)
- **AI & Computer Vision**: OpenCV, MediaPipe Face Mesh, PyTorch
- **Vector Search**: FAISS (Facebook AI Similarity Search)
- **Security**: Cryptography (AES-256 GCM), PyJWT, Passlib (bcrypt)
- **Reporting**: Pandas, XlsxWriter, ReportLab

---

## Quick Start Guide

### 1. Backend Setup & Run

```bash
cd backend
python -m venv venv
# Windows:
.\venv\Scripts\activate

pip install -r requirements.txt

# Launch FastAPI Server
uvicorn app.main:app --reload --port 8000
```
- API Documentation: `http://localhost:8000/docs`
- **Default Admin Credentials**:
  - **Email**: `admin@attendance.ai`
  - **Password**: `admin123`

---

### 2. Frontend Setup & Run

```bash
cd frontend
npm install
npm run dev
```
- Access application: `http://localhost:5173`

---

## Documentation

Detailed architecture diagrams, API specifications, and database schema documentation are available in the [`docs/`](./docs) folder:
- [API Documentation](./docs/API_DOCUMENTATION.md)
- [Architecture & Flowchart](./docs/ARCHITECTURE.md)
- [Database Schema & ER Diagram](./docs/DATABASE_SCHEMA.md)
=======
# Automatic-Attendance-Management-System-Using-Face-Recognition-
>>>>>>> 78c4eb68af12eb3424012f526fb5348044888802
