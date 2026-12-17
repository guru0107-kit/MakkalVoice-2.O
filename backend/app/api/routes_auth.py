"""Authentication routes: citizen registration, login, and session profile."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth.security import create_access_token, get_current_user, hash_password, verify_password
from app.database.db import get_db
from app.models.models import User
from app.schemas.schemas import AuthResponse, LoginRequest, RegisterRequest, UserOut
from app.services.audit_service import record_audit_log

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register_citizen(payload: RegisterRequest, db: Session = Depends(get_db)) -> AuthResponse:
    email = payload.email.strip().lower()
    if "@" not in email or "." not in email.split("@")[-1]:
        raise HTTPException(status_code=422, detail="Please enter a valid email address.")

    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise HTTPException(status_code=409, detail="An account with this email already exists.")

    user = User(
        name=payload.name.strip(),
        email=email,
        password_hash=hash_password(payload.password),
        role="citizen",
        ward=payload.ward or "Ward 1 - Adyar North",
    )
    db.add(user)
    db.flush()

    record_audit_log(
        db,
        actor_id=user.id,
        actor_email=user.email,
        actor_role="citizen",
        action="USER_REGISTERED",
        target_type="user",
        target_id=str(user.id),
        details=f"New citizen registered for {user.ward}.",
    )
    db.commit()
    db.refresh(user)

    token = create_access_token(user)
    return AuthResponse(
        access_token=token,
        user=UserOut(
            id=user.id,
            name=user.name,
            email=user.email,
            role=user.role,
            department=user.department,
            ward=user.ward,
        ),
    )


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> AuthResponse:
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    record_audit_log(
        db,
        actor_id=user.id,
        actor_email=user.email,
        actor_role=user.role,
        action="USER_LOGIN",
        target_type="user",
        target_id=str(user.id),
        details=f"Successful login as {user.role}.",
    )
    db.commit()

    token = create_access_token(user)
    return AuthResponse(
        access_token=token,
        user=UserOut(
            id=user.id,
            name=user.name,
            email=user.email,
            role=user.role,
            department=user.department,
            ward=user.ward,
        ),
    )


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)) -> UserOut:
    return UserOut(
        id=current_user.id,
        name=current_user.name,
        email=current_user.email,
        role=current_user.role,
        department=current_user.department,
        ward=current_user.ward,
    )
