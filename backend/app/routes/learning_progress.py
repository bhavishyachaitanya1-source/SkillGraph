
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import UserDB
from app.models.resume import ResumeDB

from app.services.knowledge_graph.learning_roadmap import (
    generate_career_roadmap
)

from app.services.knowledge_graph.learning_resources import (
    generate_learning_resource_report
)

from app.services.knowledge_graph.learning_progress import (
    initialize_learning_progress,
    save_learning_progress,
    get_saved_learning_progress,
    update_saved_skill_progress
)


router = APIRouter(
    prefix="/api/learning-progress",
    tags=["Learning Progress"]
)


class ProgressUpdate(BaseModel):
    status: str
    completed_hours: Optional[int] = Field(default=None, ge=0)


def verify_resume_ownership(resume_id, current_user, db):

    resume = (
        db.query(ResumeDB)
        .filter(ResumeDB.id == resume_id)
        .first()
    )

    if resume is None:
        raise HTTPException(status_code=404, detail="Resume not found.")

    if resume.profile.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You do not have access to this resume."
        )

    return resume


@router.get("/{resume_id}/{career_role}")
def get_learning_progress(
    resume_id: int,
    career_role: str,
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    verify_resume_ownership(resume_id, current_user, db)

    return get_saved_learning_progress(
        current_user.id,
        resume_id,
        career_role,
        db
    )


@router.get("/{resume_id}/{career_role}/resources")
def get_learning_resources(
    resume_id: int,
    career_role: str,
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    verify_resume_ownership(resume_id, current_user, db)

    try:
        return generate_learning_resource_report(
            resume_id=resume_id,
            career_role=career_role,
            db=db,
            user_id=current_user.id
        )

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.post("/{resume_id}/{career_role}/initialize")
def initialize_progress(
    resume_id: int,
    career_role: str,
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    verify_resume_ownership(resume_id, current_user, db)

    try:

        roadmap_result = generate_career_roadmap(
            resume_id,
            career_role,
            db,
            user_id=current_user.id
        )

        learning_steps = roadmap_result["roadmap"]["learning_steps"]

        
        # Initialize from the actual learning steps.
        progress = initialize_learning_progress(
            learning_steps
        )

        result = save_learning_progress(
            current_user.id,
            resume_id,
            career_role,
            progress,
            db
        )

        return {
            "message": "Learning roadmap initialized successfully.",
            "resume_id": resume_id,
            "career_role": career_role,
            "total_learning_skills": len(learning_steps),
            **result
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.put("/{resume_id}/{career_role}/{skill_name}")
def update_learning_progress(
    resume_id: int,
    career_role: str,
    skill_name: str,
    data: ProgressUpdate,
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    verify_resume_ownership(resume_id, current_user, db)

    try:

        result = update_saved_skill_progress(
            user_id=current_user.id,
            resume_id=resume_id,
            career_role=career_role,
            skill_name=skill_name,
            status=data.status,
            db=db,
            completed_hours=data.completed_hours
        )

        return {
            "message": "Learning progress updated successfully.",
            "result": result
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
