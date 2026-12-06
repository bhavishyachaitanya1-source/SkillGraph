from sqlalchemy import text
from app.database import engine

with engine.begin() as connection:
    connection.execute(text("""
        ALTER TABLE resume_skills
        ADD COLUMN IF NOT EXISTS evidence_type
        VARCHAR(50) NOT NULL DEFAULT 'Unclear'
    """))

print("Evidence type column added successfully!")
