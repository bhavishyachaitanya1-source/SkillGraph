
from datetime import datetime, time, timezone
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_admin
from app.models.user import UserDB
from app.models.career_skill_relationship import CareerSkillRelationshipDB
from app.models.career_skill_review_history import CareerSkillReviewHistoryDB


router = APIRouter(
    prefix="/api/admin/career-relationships",
    tags=["Career Skill Review"]
)


class CareerSkillReviewRequest(BaseModel):
    decision: Literal["APPROVED", "IRRELEVANT"]
    comment: str | None = None


@router.get("")
def get_pending_relationships(
    current_user: UserDB = Depends(require_admin),
    db: Session = Depends(get_db)
):
    relationships = (
        db.query(CareerSkillRelationshipDB)
        .filter(CareerSkillRelationshipDB.review_status == "PENDING")
        .order_by(
            CareerSkillRelationshipDB.career_name,
            CareerSkillRelationshipDB.skill_name
        )
        .all()
    )

    return {
        "total": len(relationships),
        "relationships": [
            {
                "id": item.id,
                "career_name": item.career_name,
                "skill_name": item.skill_name,
                "relationship": item.relationship,
                "proficiency": item.proficiency,
                "confidence": item.confidence,
                "source": item.source,
                "review_status": item.review_status
            }
            for item in relationships
        ]
    }


@router.patch("/{relationship_id}/review")
def review_relationship(
    relationship_id: int,
    request: CareerSkillReviewRequest,
    current_user: UserDB = Depends(require_admin),
    db: Session = Depends(get_db)
):
    item = (
        db.query(CareerSkillRelationshipDB)
        .filter(CareerSkillRelationshipDB.id == relationship_id)
        .with_for_update()
        .first()
    )

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Career-skill relationship not found."
        )

    if item.review_status != "PENDING":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This relationship has already been reviewed."
        )

    previous_status = item.review_status
    item.review_status = request.decision
    item.is_verified = request.decision == "APPROVED"
    item.reviewed_by = current_user.id
    item.review_comment = request.comment
    item.reviewed_at = datetime.now(timezone.utc)

    history = CareerSkillReviewHistoryDB(
        relationship_id=item.id,
        previous_status=previous_status,
        new_status=request.decision,
        reviewer_id=current_user.id,
        review_comment=request.comment
    )

    try:
        db.add(history)
        db.commit()
        db.refresh(item)
    except Exception:
        db.rollback()
        raise

    return {
        "message": "Career-skill relationship reviewed successfully.",
        "relationship_id": item.id,
        "career_name": item.career_name,
        "skill_name": item.skill_name,
        "review_status": item.review_status,
        "is_verified": item.is_verified,
        "reviewed_by": item.reviewed_by
    }
