from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional
from datetime import datetime

# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    name: str

class UserCreate(UserBase):
    password: str
    age: int
    fitness_goal: str

class UserResponse(UserBase):
    id: int
    age: int
    weight: float
    height: float
    fitness_goal: str
    role: str
    is_active: bool
    privacy_level: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AdminUserResponse(UserResponse):
    pass

class UserUpdate(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = None
    weight: Optional[float] = None
    height: Optional[float] = None
    fitness_goal: Optional[str] = None

# Auth Schemas
class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

class AdminLoginRequest(BaseModel):
    email: EmailStr
    password: str

class AdminLoginResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse
    role: str

class SignupRequest(BaseModel):
    email: EmailStr
    name: str
    password: str
    age: int
    fitness_goal: str

class SignupResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

# Workout Schemas
class WorkoutBase(BaseModel):
    type: str
    duration: int
    intensity: str
    notes: Optional[str] = None

class WorkoutCreate(WorkoutBase):
    pass

class WorkoutResponse(WorkoutBase):
    id: int
    user_id: int
    calories_burned: float
    date: datetime

    model_config = ConfigDict(from_attributes=True)

# Meal Schemas
class MealBase(BaseModel):
    type: str
    name: str
    calories: float
    protein: Optional[float] = 0
    carbs: Optional[float] = 0
    fat: Optional[float] = 0

class MealCreate(MealBase):
    pass

class MealResponse(MealBase):
    id: int
    user_id: int
    date: datetime

    model_config = ConfigDict(from_attributes=True)

# Diet Plan Schemas
class DietPlanRequest(BaseModel):
    pass

class DietPlanResponse(BaseModel):
    plan: str
    recommendations: Optional[str] = None

# Token Schema
class Token(BaseModel):
    access_token: str
    token_type: str
