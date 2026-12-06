
from database import engine, Base
from app.models.profile import UserProfileDB, SkillDB

print("Creating SkillGraph database tables...")

Base.metadata.create_all(bind=engine)

print("SkillGraph tables created successfully!")
