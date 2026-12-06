from sqlalchemy import text
from app.database import engine

with engine.begin() as connection:
    connection.execute(text("""
        ALTER TABLE resume_skills
        ADD COLUMN IF NOT EXISTS confidence_score
        INTEGER NOT NULL DEFAULT 0
    """))

print("Confidence score column added successfully!")
