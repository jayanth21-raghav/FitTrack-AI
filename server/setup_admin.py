"""Script to setup admin user and create database tables"""
from app.database import Base, engine, SessionLocal, User
from app.security import get_password_hash
import os
from dotenv import load_dotenv

load_dotenv()

# Drop all tables and recreate
Base.metadata.drop_all(bind=engine)
print("✓ Old tables dropped")

# Create all tables
Base.metadata.create_all(bind=engine)
print("✓ Database tables created")

# Create admin user
db = SessionLocal()

# Check if admin already exists
admin_email = "jayanthp083@gmail.com"
admin = db.query(User).filter(User.email == admin_email).first()

if not admin:
    admin_user = User(
        email=admin_email,
        name="Admin User",
        hashed_password=get_password_hash("JayanthP0022"),
        age=25,
        role="admin"
    )
    db.add(admin_user)
    db.commit()
    print(f"✓ Admin user created: {admin_email}")
else:
    print(f"✓ Admin user already exists: {admin_email}")

db.close()
print("✓ Setup complete!")
