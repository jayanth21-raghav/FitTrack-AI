from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from datetime import timedelta

from app.database import get_db
from app.schemas import LoginRequest, SignupRequest, LoginResponse, SignupResponse, AdminLoginRequest, AdminLoginResponse
from app.security import (
    verify_password, get_password_hash, create_access_token,
    ACCESS_TOKEN_EXPIRE_MINUTES, decode_token
)
from app.database import User
from app.database import LoginEvent

router = APIRouter()

# User Signup
@router.post("/signup", response_model=SignupResponse)
async def signup(user_data: SignupRequest, db: Session = Depends(get_db)):
    # Check if user already exists
    db_user = db.query(User).filter(User.email == user_data.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Create new user
    hashed_password = get_password_hash(user_data.password)
    db_user = User(
        email=user_data.email,
        name=user_data.name,
        hashed_password=hashed_password,
        age=user_data.age,
        fitness_goal=user_data.fitness_goal,
        role="user",
        privacy_level="private"
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": db_user.email, "role": db_user.role}, expires_delta=access_token_expires
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": db_user
    }

# User Login
@router.post("/login", response_model=LoginResponse)
async def login(user_data: LoginRequest, request: Request, db: Session = Depends(get_db)):
    # Find user
    db_user = db.query(User).filter(User.email == user_data.email).first()
    if not db_user or not verify_password(user_data.password, db_user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    if hasattr(db_user, 'is_active') and not db_user.is_active:
        raise HTTPException(status_code=403, detail="Account suspended")

    if db_user.role != "user":
        raise HTTPException(status_code=401, detail="Use admin login for admin account")

    # Record login event
    ip = request.client.host if request and request.client else None
    try:
        db.add(LoginEvent(user_id=db_user.id, ip_address=ip))
        db.commit()
    except Exception:
        pass

    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": db_user.email, "role": db_user.role}, expires_delta=access_token_expires
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": db_user
    }

# Admin Login
@router.post("/admin-login", response_model=AdminLoginResponse)
async def admin_login(admin_data: AdminLoginRequest, request: Request, db: Session = Depends(get_db)):
    # Find admin user
    db_user = db.query(User).filter(User.email == admin_data.email).first()
    if not db_user or not verify_password(admin_data.password, db_user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid admin email or password")
    if hasattr(db_user, 'is_active') and not db_user.is_active:
        raise HTTPException(status_code=403, detail="Account suspended")
    
    if db_user.role != "admin":
        raise HTTPException(status_code=403, detail="This account is not an admin account")

    # Record login event
    ip = request.client.host if request and request.client else None
    try:
        db.add(LoginEvent(user_id=db_user.id, ip_address=ip))
        db.commit()
    except Exception:
        pass

    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": db_user.email, "role": db_user.role}, expires_delta=access_token_expires
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": db_user,
        "role": "admin"
    }

# Refresh Token
@router.post("/refresh")
async def refresh_token(token: str):
    payload = decode_token(token)
    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid token")
    # Decode token payload; `create_access_token` stores the subject in the "sub" claim
    email = payload.get("sub") if isinstance(payload, dict) else None
    role = payload.get("role", "user") if isinstance(payload, dict) else "user"

    if email is None:
        raise HTTPException(status_code=401, detail="Invalid token payload")
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": email, "role": role}, expires_delta=access_token_expires
    )

    return {"access_token": access_token, "token_type": "bearer"}
