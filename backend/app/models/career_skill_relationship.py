
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    DateTime,
    Text,
    UniqueConstraint,
    func,
)

from app.database import Base


class CareerSkillRelationshipDB(Base):
    __tablename__ = "career_skill_relationships"

    __table_args__ = (
        UniqueConstraint(
            "career_name",
            "skill_name",
            name="unique_career_skill_relationship"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    # Career and skill relationship
    career_name = Column(String(150), nullable=False, index=True)
    skill_name = Column(String(150), nullable=False, index=True)

    # Existing taxonomy metadata
    relationship = Column(String(50), nullable=False)
    proficiency = Column(String(50), nullable=False)
    confidence = Column(Float, nullable=False)
    confidence_level = Column(String(30), nullable=False)
    source = Column(String(150), nullable=False)

    # Administrative review state
    review_status = Column(
        String(30),
        default="PENDING",
        nullable=False,
        index=True
    )
    is_verified = Column(Boolean, default=False, nullable=False)

    reviewed_by = Column(Integer, nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    review_comment = Column(Text, nullable=True)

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
