
from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    DateTime,
    JSON,
    func
)
from sqlalchemy.orm import relationship

from app.database import Base

# Import related models so SQLAlchemy registers them
from app.models.user import UserDB
from app.models.profile import UserProfileDB


class ResumeDB(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)

    profile_id = Column(
        Integer,
        ForeignKey("user_profiles.id"),
        nullable=False
    )

    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), nullable=False)
    file_type = Column(String(20), nullable=False)
    file_size_bytes = Column(Integer, nullable=False)

    # Structured resume information
    education = Column(JSON, nullable=True)
    projects = Column(JSON, nullable=True)
    experience = Column(JSON, nullable=True)
    certifications = Column(JSON, nullable=True)

    uploaded_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    profile = relationship("UserProfileDB")

    skills = relationship(
        "ResumeSkillDB",
        back_populates="resume",
        cascade="all, delete-orphan"
    )


class ResumeSkillDB(Base):
    __tablename__ = "resume_skills"

    id = Column(Integer, primary_key=True, index=True)

    resume_id = Column(
        Integer,
        ForeignKey("resumes.id"),
        nullable=False
    )

    name = Column(String(150), nullable=False)
    category = Column(String(100), nullable=False)

    # Evidence classification
    evidence_type = Column(
        String(50),
        nullable=False,
        default="Unclear"
    )

    # Evidence confidence score from 0 to 100
    confidence_score = Column(
        Integer,
        nullable=False,
        default=0
    )

    evidence = Column(JSON, nullable=False)

    # Actual proficiency is kept separate from confidence
    proficiency = Column(String(50), nullable=True)

    sub_skills = Column(JSON, nullable=False)

    resume = relationship(
        "ResumeDB",
        back_populates="skills"
    )

# ==========================================
# RESUME STUDIO - EDITABLE RESUME DOCUMENTS
# ==========================================

from sqlalchemy import Text


class ResumeDocumentDB(Base):
    __tablename__ = "resume_documents"

    id = Column(Integer, primary_key=True, index=True)

    profile_id = Column(
        Integer,
        ForeignKey("user_profiles.id"),
        nullable=False,
        index=True
    )

    # Optional link to the original uploaded resume.
    # The original upload is never modified.
    source_resume_id = Column(
        Integer,
        ForeignKey("resumes.id", ondelete="SET NULL"),
        nullable=True
    )

    title = Column(String(255), nullable=False, default="My Resume")

    template = Column(
        String(30),
        nullable=False,
        default="india"
    )

    contact = Column(JSON, nullable=True)

    summary = Column(Text, nullable=True)

    education = Column(JSON, nullable=True)
    projects = Column(JSON, nullable=True)
    experience = Column(JSON, nullable=True)
    certifications = Column(JSON, nullable=True)
    skills = Column(JSON, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    profile = relationship("UserProfileDB")
    source_resume = relationship("ResumeDB")
