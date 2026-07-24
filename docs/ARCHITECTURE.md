# Architecture Diagram & Pipeline Workflow

## AI Recognition & Anti-Spoofing Liveness Pipeline

```mermaid
flowchart TD
    A[Webcam Feed / HTML5 Canvas] --> B[FastAPI Endpoint: /process-frame]
    B --> C[MediaPipe 3D Landmark Extractor]
    C --> D[Liveness Challenge Engine]
    
    D -->|Calculate EAR / MAR / SolvePnP| E{Liveness Validated?}
    E -->|No| F[Prompt User: Blink / Turn Left / Smile]
    E -->|Yes| G[512D Vector Embedding Extraction]
    
    G --> H[FAISS Index Search]
    H -->|Cosine Similarity >= 0.65| I{Student Matched?}
    I -->|Yes| J[Check Anti-Replay Session Cooldown]
    J -->|Pass| K[Mark Attendance in DB & Audit Log]
    K --> L[Return HUD Status: Green / Recognized]
```

## Security & Encryption Flow

1. **Multi-Angle Capture**: 30 images captured during registration.
2. **Feature Extraction**: 512-dimensional normalized floating point vectors extracted in memory.
3. **AES-256 GCM**: Vector arrays encrypted with AES-256 before storing in SQLite/PostgreSQL.
4. **Zero Raw Storage**: Transient image buffers deleted immediately after embedding generation.
