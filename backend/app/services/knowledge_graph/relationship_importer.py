
from sqlalchemy.orm import Session

from app.models.career_skill_relationship import CareerSkillRelationshipDB
from app.services.knowledge_graph.skill_taxonomy import (
    CAREER_SKILL_RELATIONSHIPS,
)


def import_career_skill_relationships(db: Session) -> int:
    """
    Import taxonomy relationships as pending review suggestions.

    Existing records are never overwritten.
    """

    existing_count = (
        db.query(CareerSkillRelationshipDB).count()
    )

    if existing_count > 0:
        raise ValueError(
            f"Import stopped: {existing_count} relationships already exist."
        )

    records = []

    for career_name, skills in CAREER_SKILL_RELATIONSHIPS.items():
        for skill_name, metadata in skills.items():

            records.append(
                CareerSkillRelationshipDB(
                    career_name=career_name,
                    skill_name=skill_name,
                    relationship=metadata["relationship"],
                    proficiency=metadata["proficiency"],
                    confidence=metadata["confidence"],
                    confidence_level=metadata["confidence_level"],
                    source=metadata["source"],
                    review_status="PENDING",
                    is_verified=False,
                    reviewed_by=None,
                    reviewed_at=None,
                    review_comment=None,
                )
            )

    try:
        db.add_all(records)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return len(records)
