
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import UserDB
from app.models.resume import ResumeDB

from app.services.knowledge_graph.career_matcher import (
    recommend_careers
)

from app.services.knowledge_graph.skill_gap_analyzer import (
    generate_skill_gap_report
)


router = APIRouter(
    prefix="/api/career-intelligence",
    tags=["Career Intelligence"]
)


def verify_resume_ownership(
    resume_id: int,
    current_user: UserDB,
    db: Session
):

    resume = (
        db.query(ResumeDB)
        .filter(ResumeDB.id == resume_id)
        .first()
    )

    if resume is None:
        raise HTTPException(
            status_code=404,
            detail="Resume not found."
        )

    if (
        not resume.profile
        or resume.profile.user_id != current_user.id
    ):
        raise HTTPException(
            status_code=403,
            detail="You do not have access to this resume."
        )

    return resume


@router.get("/{resume_id}/recommendations")
def get_career_recommendations(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user)
):

    verify_resume_ownership(
        resume_id,
        current_user,
        db
    )

    try:

        return recommend_careers(
            resume_id,
            db,
            user_id=current_user.id
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.get("/{resume_id}/skill-gaps")
def get_career_skill_gaps(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user)
):

    verify_resume_ownership(
        resume_id,
        current_user,
        db
    )

    try:

        return generate_skill_gap_report(
            resume_id,
            db,
            user_id=current_user.id
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
