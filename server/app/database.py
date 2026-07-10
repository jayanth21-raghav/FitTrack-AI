from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, Text, inspect, text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import os

# Database URL
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./fittrack.db")

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Database Models
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    name = Column(String)
    hashed_password = Column(String)
    age = Column(Integer, default=0)
    weight = Column(Float, default=0)
    height = Column(Float, default=0)
    fitness_goal = Column(String, default="maintenance")
    role = Column(String, default="user")  # "user" or "admin"
    privacy_level = Column(String, default="private")  # "public" or "private"
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    workouts = relationship("Workout", back_populates="user", cascade="all, delete-orphan")
    meals = relationship("Meal", back_populates="user", cascade="all, delete-orphan")

class Workout(Base):
    __tablename__ = "workouts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    exercise_type = Column(String, default="general")  # cardio, strength, flexibility, etc.
    type = Column(String)  # cardio, strength, flexibility, sports, other
    duration = Column(Integer)  # in minutes
    intensity = Column(String)  # low, medium, high
    intensity_score = Column(Integer, default=5)  # 1-10 scale for AI analysis
    calories_burned = Column(Float, default=0)
    notes = Column(Text)
    date = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="workouts")

class Meal(Base):
    __tablename__ = "meals"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    type = Column(String)  # breakfast, lunch, dinner, snack
    name = Column(String)
    calories = Column(Float)
    protein = Column(Float, default=0)
    carbs = Column(Float, default=0)
    fat = Column(Float, default=0)
    date = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="meals")

class DietPlan(Base):
    __tablename__ = "diet_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    plan_text = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    recommendations = Column(Text)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    admin_id = Column(Integer, ForeignKey("users.id"))
    target_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String)
    details = Column(Text)
    admin_email = Column(String, nullable=True)
    admin_name = Column(String, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)


class LoginEvent(Base):
    __tablename__ = "login_events"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    ip_address = Column(String, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)

# Create tables and ensure existing databases get the new privacy column
Base.metadata.create_all(bind=engine)


def ensure_user_privacy_column():
    inspector = inspect(engine)
    columns = [column["name"] for column in inspector.get_columns("users")]
    if "privacy_level" not in columns:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE users ADD COLUMN privacy_level VARCHAR DEFAULT 'private'"))

    if "is_active" not in columns:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE users ADD COLUMN is_active BOOLEAN DEFAULT 1"))


def ensure_audit_log_columns():
    inspector = inspect(engine)
    if "audit_logs" not in inspector.get_table_names():
        return

    columns = [column["name"] for column in inspector.get_columns("audit_logs")]
    if "admin_email" not in columns:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE audit_logs ADD COLUMN admin_email VARCHAR"))
    if "admin_name" not in columns:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE audit_logs ADD COLUMN admin_name VARCHAR"))


ensure_user_privacy_column()
ensure_audit_log_columns()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
