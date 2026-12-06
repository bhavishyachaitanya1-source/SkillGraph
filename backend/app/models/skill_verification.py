
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    func,
)

from app.database import Base


class UserSkillVerificationDB(Base):
    __tablename__ = "user_skill_verifications"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "resume_id",
            "skill_name",
            name="unique_user_resume_skill_verification",
        ),
    )

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    resume_id = Column(
        Integer,
        ForeignKey("resumes.id"),
        nullable=False,
        index=True
    )

    skill_name = Column(
        String(150),
        nullable=False
    )

    is_confirmed = Column(
        Boolean,
        default=False,
        nullable=False
    )

    proficiency = Column(
        String(50),
        nullable=True
    )

    evidence = Column(
        Text,
        nullable=True
    )

    verification_status = Column(
        String(50),
        default="Pending",
        nullable=False
    )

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
