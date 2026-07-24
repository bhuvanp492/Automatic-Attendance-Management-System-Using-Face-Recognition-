# Database ER Diagram & Schema

```mermaid
erDiagram
    ADMINS ||--o{ LOGS : writes
    STUDENTS ||--|| EMBEDDINGS : has
    STUDENTS ||--o{ ATTENDANCE : logs

    ADMINS {
        int id PK
        string uuid
        string email
        string hashed_password
        string full_name
        string role
        boolean is_active
        datetime created_at
    }

    STUDENTS {
        int id PK
        string uuid
        string student_id
        string register_number
        string name
        string department
        string year
        string section
        string phone
        string email
        boolean is_active
        datetime created_at
    }

    EMBEDDINGS {
        int id PK
        string uuid
        int student_id FK
        text encrypted_vector
        int vector_dimension
        int captured_angles_count
        datetime created_at
    }

    ATTENDANCE {
        int id PK
        string uuid
        int student_id FK
        datetime timestamp
        string date
        string status
        float confidence_score
        boolean liveness_verified
        string verification_method
    }

    LOGS {
        int id PK
        string uuid
        int admin_id FK
        string action
        text details
        datetime created_at
    }
```
