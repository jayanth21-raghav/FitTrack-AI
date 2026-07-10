from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel

from app.database import get_db, User, Workout, Meal, AuditLog, LoginEvent
from app.schemas import AdminUserResponse, WorkoutCreate, WorkoutResponse, MealCreate, MealResponse
from app.security import decode_token
from app.database import AuditLog
from datetime import datetime
from fastapi import Path
from sqlalchemy import func

router = APIRouter()


class AdminUserUpdate(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = None
    weight: Optional[float] = None
    height: Optional[float] = None
    fitness_goal: Optional[str] = None
    role: Optional[str] = None
    privacy_level: Optional[str] = None


class PrivacyUpdateRequest(BaseModel):
    privacy_level: str


def get_current_admin(authorization: str = Header(None), db: Session = Depends(get_db)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Not authenticated")

    try:
        token = authorization.split(" ")[1]
        payload = decode_token(token)
        if payload is None:
            raise HTTPException(status_code=401, detail="Invalid token")

        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=401, detail="Invalid token")

        user = db.query(User).filter(User.email == email).first()
        if user is None:
            raise HTTPException(status_code=401, detail="User not found")
        if hasattr(user, 'is_active') and not user.is_active:
            raise HTTPException(status_code=403, detail="Account suspended")
        if user.role != "admin":
            raise HTTPException(status_code=403, detail="Admin access required")

        return user
    except (IndexError, AttributeError):
        raise HTTPException(status_code=401, detail="Invalid token format")


@router.get("/users", response_model=List[AdminUserResponse])
async def list_users(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return db.query(User).order_by(User.created_at.desc()).all()


@router.get("/users/{user_id}", response_model=AdminUserResponse)
async def get_user_details(
    user_id: int,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.get("/users/{user_id}/logins")
async def get_user_logins(
    user_id: int,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    events = db.query(LoginEvent).filter(LoginEvent.user_id == user_id).order_by(LoginEvent.timestamp.desc()).limit(50).all()
    return [ {"id": e.id, "ip": e.ip_address, "timestamp": e.timestamp.isoformat()} for e in events ]


@router.post("/users/{user_id}/workouts", response_model=WorkoutResponse)
async def admin_add_workout(
    user_id: int,
    workout: WorkoutCreate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    # calculate calories similar to user endpoint
    calorie_multiplier = {"low":3, "medium":5, "high":8}
    calories = workout.duration * calorie_multiplier.get(workout.intensity, 5)
    db_workout = Workout(
        user_id=db_user.id,
        type=workout.type,
        duration=workout.duration,
        intensity=workout.intensity,
        calories_burned=calories,
        notes=workout.notes
    )
    db.add(db_workout)
    db.commit()
    db.refresh(db_workout)
    # audit
    log = AuditLog(admin_id=current_admin.id, target_user_id=db_user.id, action="add_workout", details=f"Added workout id={db_workout.id}", timestamp=datetime.utcnow())
    db.add(log); db.commit()
    return db_workout


@router.post("/users/{user_id}/meals", response_model=MealResponse)
async def admin_add_meal(
    user_id: int,
    meal: MealCreate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    db_meal = Meal(
        user_id=db_user.id,
        type=meal.type,
        name=meal.name,
        calories=meal.calories,
        protein=meal.protein,
        carbs=meal.carbs,
        fat=meal.fat
    )
    db.add(db_meal)
    db.commit()
    db.refresh(db_meal)
    # audit
    log = AuditLog(admin_id=current_admin.id, target_user_id=db_user.id, action="add_meal", details=f"Added meal id={db_meal.id}", timestamp=datetime.utcnow())
    db.add(log); db.commit()
    return db_meal


@router.put("/users/{user_id}", response_model=AdminUserResponse)
async def update_user_details(
    user_id: int,
    user_update: AdminUserUpdate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user_update.name is not None:
        user.name = user_update.name
    if user_update.age is not None:
        user.age = user_update.age
    if user_update.weight is not None:
        user.weight = user_update.weight
    if user_update.height is not None:
        user.height = user_update.height
    if user_update.fitness_goal is not None:
        user.fitness_goal = user_update.fitness_goal
    if user_update.role is not None:
        user.role = user_update.role
    if user_update.privacy_level is not None:
        user.privacy_level = user_update.privacy_level

    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/users/{user_id}/promote", response_model=AdminUserResponse)
async def promote_user(
    user_id: int = Path(...),
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    if current_admin.id == user_id:
        raise HTTPException(status_code=400, detail="Cannot change own role")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.role = "admin"
    db.add(user)
    db.commit()
    db.refresh(user)
    # Audit log
    log = AuditLog(admin_id=current_admin.id, target_user_id=user.id, action="promote", details=f"Promoted to admin", admin_email=current_admin.email, admin_name=current_admin.name, timestamp=datetime.utcnow())
    db.add(log)
    db.commit()
    return user


@router.post("/users/{user_id}/demote", response_model=AdminUserResponse)
async def demote_user(
    user_id: int = Path(...),
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    if current_admin.id == user_id:
        raise HTTPException(status_code=400, detail="Cannot change own role")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.role = "user"
    db.add(user)
    db.commit()
    db.refresh(user)
    # Audit log
    log = AuditLog(admin_id=current_admin.id, target_user_id=user.id, action="demote", details=f"Demoted to user", admin_email=current_admin.email, admin_name=current_admin.name, timestamp=datetime.utcnow())
    db.add(log)
    db.commit()
    return user


@router.put("/users/{user_id}/suspend", response_model=AdminUserResponse)
async def suspend_user(
    user_id: int = Path(...),
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    if current_admin.id == user_id:
        raise HTTPException(status_code=400, detail="Cannot suspend yourself")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = False
    db.add(user)
    db.commit()
    db.refresh(user)
    # Audit log
    log = AuditLog(admin_id=current_admin.id, target_user_id=user.id, action="suspend", details=f"Suspended account", admin_email=current_admin.email, admin_name=current_admin.name, timestamp=datetime.utcnow())
    db.add(log)
    db.commit()
    return user


@router.put("/users/{user_id}/reactivate", response_model=AdminUserResponse)
async def reactivate_user(
    user_id: int = Path(...),
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = True
    db.add(user)
    db.commit()
    db.refresh(user)
    # Audit log
    log = AuditLog(admin_id=current_admin.id, target_user_id=user.id, action="reactivate", details=f"Reactivated account", admin_email=current_admin.email, admin_name=current_admin.name, timestamp=datetime.utcnow())
    db.add(log)
    db.commit()
    return user


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int = Path(...),
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    if current_admin.id == user_id:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    # Soft-delete: mark as inactive
    user.is_active = False
    db.add(user)
    db.commit()
    # Audit log
    log = AuditLog(admin_id=current_admin.id, target_user_id=user.id, action="soft_delete", details=f"Soft-deleted (suspended) account", admin_email=current_admin.email, admin_name=current_admin.name, timestamp=datetime.utcnow())
    db.add(log)
    db.commit()
    return {"detail": "User soft-deleted (suspended)"}


@router.get("/metrics")
async def get_metrics(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    total_users = db.query(func.count(User.id)).scalar()
    total_admins = db.query(func.count(User.id)).filter(User.role == "admin").scalar()
    suspended = db.query(func.count(User.id)).filter(User.is_active == False).scalar()
    recent_users = db.query(User).order_by(User.created_at.desc()).limit(5).all()
    recent_simple = [
        {
            "id": u.id,
            "email": u.email,
            "name": u.name,
            "role": u.role,
            "is_active": bool(u.is_active),
            "created_at": u.created_at.isoformat() if u.created_at else None
        }
        for u in recent_users
    ]
    return {
        "total_users": total_users,
        "total_admins": total_admins,
        "suspended": suspended,
        "recent_users": recent_simple
    }


@router.get("/audit")
async def get_audit_logs(
    page: int = 1,
    per_page: int = 20,
    action: Optional[str] = None,
    admin_email: Optional[str] = None,
    target_user_id: Optional[int] = None,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    query = db.query(AuditLog)
    if action:
        query = query.filter(AuditLog.action == action)
    if admin_email:
        query = query.filter(AuditLog.admin_email == admin_email)
    if target_user_id:
        query = query.filter(AuditLog.target_user_id == target_user_id)

    total = query.count()
    logs = query.order_by(AuditLog.timestamp.desc()).offset((page-1)*per_page).limit(per_page).all()
    result = []
    for l in logs:
        result.append({
            "id": l.id,
            "admin_id": l.admin_id,
            "admin_email": l.admin_email,
            "admin_name": l.admin_name,
            "target_user_id": l.target_user_id,
            "action": l.action,
            "details": l.details,
            "timestamp": l.timestamp.isoformat() if l.timestamp else None
        })
    return {"logs": result, "page": page, "per_page": per_page, "total": total}


@router.put("/users/{user_id}/privacy", response_model=AdminUserResponse)
async def update_user_privacy(
    user_id: int,
    privacy_request: PrivacyUpdateRequest,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if privacy_request.privacy_level not in {"public", "private"}:
        raise HTTPException(status_code=400, detail="privacy_level must be 'public' or 'private'")

    user.privacy_level = privacy_request.privacy_level
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
