
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
    func
)

from app.database import Base


class LearningProgressDB(Base):
    __tablename__ = "learning_progress"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    resume_id = Column(
        Integer,
        ForeignKey("resumes.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    career_role = Column(String(150), nullable=False)
    skill = Column(String(150), nullable=False)
    step = Column(Integer, nullable=False)

    estimated_learning_hours = Column(
        Integer,
        nullable=False,
        default=0
    )

    completed_learning_hours = Column(
        Integer,
        nullable=False,
        default=0
    )

    status = Column(
        String(30),
        nullable=False,
        default="Not Started"
    )

    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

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

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "resume_id",
            "career_role",
            "skill",
            name="uq_user_resume_role_skill"
        ),
        CheckConstraint(
            "estimated_learning_hours >= 0",
            name="check_estimated_hours"
        ),
        CheckConstraint(
            "completed_learning_hours >= 0",
            name="check_completed_hours"
        ),
        CheckConstraint(
            "completed_learning_hours <= estimated_learning_hours",
            name="check_progress_hours"
        ),
    )
