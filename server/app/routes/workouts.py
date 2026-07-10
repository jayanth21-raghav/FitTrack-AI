from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List

from app.database import get_db, Workout, User
from app.schemas import WorkoutCreate, WorkoutResponse
from app.security import decode_token

router = APIRouter()

def get_current_user(authorization: str = Header(None), db: Session = Depends(get_db)):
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

        return user
    except (IndexError, AttributeError):
        raise HTTPException(status_code=401, detail="Invalid token format")

@router.post("/", response_model=WorkoutResponse)
async def create_workout(
    workout: WorkoutCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Calculate estimated calories burned based on intensity and duration
    calorie_multiplier = {
        "low": 3,
        "medium": 5,
        "high": 8
    }
    calories = workout.duration * calorie_multiplier.get(workout.intensity, 5)

    db_workout = Workout(
        user_id=current_user.id,
        type=workout.type,
        duration=workout.duration,
        intensity=workout.intensity,
        calories_burned=calories,
        notes=workout.notes
    )
    db.add(db_workout)
    db.commit()
    db.refresh(db_workout)
    return db_workout

@router.get("/", response_model=List[WorkoutResponse])
async def get_workouts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(Workout).filter(Workout.user_id == current_user.id).order_by(Workout.date.desc()).all()

@router.get("/weekly", response_model=List[WorkoutResponse])
async def get_weekly_workouts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    one_week_ago = datetime.utcnow() - timedelta(days=7)
    return db.query(Workout).filter(
        Workout.user_id == current_user.id,
        Workout.date >= one_week_ago
    ).order_by(Workout.date.desc()).all()

@router.delete("/{workout_id}")
async def delete_workout(
    workout_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    workout = db.query(Workout).filter(
        Workout.id == workout_id,
        Workout.user_id == current_user.id
    ).first()

    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")

    db.delete(workout)
    db.commit()
    return {"message": "Workout deleted"}
