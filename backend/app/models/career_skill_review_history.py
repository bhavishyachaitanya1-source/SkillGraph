
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, func

from app.database import Base


class CareerSkillReviewHistoryDB(Base):
    __tablename__ = "career_skill_review_history"

    id = Column(Integer, primary_key=True, index=True)

    # Relationship being reviewed
    relationship_id = Column(
        Integer,
        ForeignKey("career_skill_relationships.id"),
        nullable=False,
        index=True
    )

    # Review decision
    previous_status = Column(String(30), nullable=True)
    new_status = Column(String(30), nullable=False)

    # Administrator who made the decision
    reviewer_id = Column(Integer, nullable=False)

    review_comment = Column(Text, nullable=True)

    reviewed_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
