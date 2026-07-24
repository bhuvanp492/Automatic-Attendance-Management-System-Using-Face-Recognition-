from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.core.db import get_db
from app.core.security import verify_password, get_password_hash, create_access_token, decode_access_token
from app.models.models import Admin, AuditLog
from app.schemas.schemas import LoginRequest, TokenResponse, AdminProfile

router = APIRouter(prefix="/auth", tags=["Authentication"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

def get_current_admin(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> Admin:
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    email: str = payload.get("sub")
    admin = db.query(Admin).filter(Admin.email == email, Admin.is_active == True).first()
    if not admin:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Admin user not found")
    return admin

@router.post("/login", response_model=TokenResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    admin = db.query(Admin).filter(Admin.email == req.email, Admin.is_active == True).first()
    if not admin or not verify_password(req.password, admin.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    access_token = create_access_token(data={"sub": admin.email, "role": admin.role})
    
    # Audit Log
    log = AuditLog(admin_id=admin.id, action="ADMIN_LOGIN", details=f"Admin {admin.email} logged in")
    db.add(log)
    db.commit()

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user_id=admin.uuid,
        email=admin.email,
        full_name=admin.full_name,
        role=admin.role
    )

@router.get("/me", response_model=AdminProfile)
def get_me(current_admin: Admin = Depends(get_current_admin)):
    return current_admin
