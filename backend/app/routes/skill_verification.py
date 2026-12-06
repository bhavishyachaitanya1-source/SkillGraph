
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.resume import ResumeDB, ResumeSkillDB
from app.models.skill_verification import UserSkillVerificationDB
from app.schemas.skill_verification import (
    SkillVerificationCreate,
    SkillVerificationResponse,
)
from app.dependencies import get_current_user


router = APIRouter(
    prefix="/api/skill-verification",
    tags=["Skill Verification"],
)


ALLOWED_PROFICIENCY = {
    "Beginner",
    "Intermediate",
    "Advanced",
    "Expert",
}


def verify_resume_ownership(
    resume_id: int,
    current_user,
    db: Session,
):
    resume = (
        db.query(ResumeDB)
        .filter(ResumeDB.id == resume_id)
        .first()
    )

    if not resume:
        raise HTTPException(
            status_code=404,
            detail="Resume not found.",
        )

    if (
        not resume.profile
        or resume.profile.user_id != current_user.id
    ):
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to access this resume.",
        )

    return resume


@router.get(
    "/{resume_id}",
    response_model=list[SkillVerificationResponse],
)
def get_skill_verifications(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    verify_resume_ownership(resume_id, current_user, db)

    return (
        db.query(UserSkillVerificationDB)
        .filter(
            UserSkillVerificationDB.user_id == current_user.id,
            UserSkillVerificationDB.resume_id == resume_id,
        )
        .order_by(UserSkillVerificationDB.skill_name)
        .all()
    )


@router.post(
    "/{resume_id}",
    response_model=SkillVerificationResponse,
)
def save_skill_verification(
    resume_id: int,
    data: SkillVerificationCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    verify_resume_ownership(resume_id, current_user, db)

    skill_name = data.skill_name.strip()

    if not skill_name:
        raise HTTPException(
            status_code=400,
            detail="Skill name cannot be empty.",
        )
        # Validate that the skill belongs to this resume.
    resume_skills = (
        db.query(ResumeSkillDB)
        .filter(ResumeSkillDB.resume_id == resume_id)
        .all()
    )

    extracted_skill_map = {
        skill.name.strip().casefold(): skill.name.strip()
        for skill in resume_skills
        if skill.name and skill.name.strip()
    }

    normalized_skill_name = skill_name.casefold()

    if normalized_skill_name not in extracted_skill_map:
        raise HTTPException(
            status_code=400,
            detail="This skill was not found in the selected resume.",
        )

    skill_name = extracted_skill_map[normalized_skill_name]

    if data.proficiency and data.proficiency not in ALLOWED_PROFICIENCY:
        raise HTTPException(
            status_code=400,
            detail="Invalid proficiency level.",
        )

    if data.is_confirmed and not data.proficiency:
        raise HTTPException(
            status_code=400,
            detail="Select a proficiency level before confirming a skill.",
        )

    verification = (
        db.query(UserSkillVerificationDB)
        .filter(
            UserSkillVerificationDB.user_id == current_user.id,
            UserSkillVerificationDB.resume_id == resume_id,
            UserSkillVerificationDB.skill_name.ilike(skill_name),
        )
        .first()
    )

    if verification:
        verification.is_confirmed = data.is_confirmed
        verification.proficiency = data.proficiency
        verification.evidence = data.evidence
        verification.verification_status = (
            "User Confirmed" if data.is_confirmed else "Pending"
        )
    else:
        verification = UserSkillVerificationDB(
            user_id=current_user.id,
            resume_id=resume_id,
            skill_name=skill_name,
            is_confirmed=data.is_confirmed,
            proficiency=data.proficiency,
            evidence=data.evidence,
            verification_status=(
                "User Confirmed" if data.is_confirmed else "Pending"
            ),
        )

        db.add(verification)

    try:
        db.commit()
        db.refresh(verification)
        return verification
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to save skill verification.",
        )


@router.delete("/{resume_id}/{skill_name}")
def delete_skill_verification(
    resume_id: int,
    skill_name: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    verify_resume_ownership(resume_id, current_user, db)

    verification = (
        db.query(UserSkillVerificationDB)
        .filter(
            UserSkillVerificationDB.user_id == current_user.id,
            UserSkillVerificationDB.resume_id == resume_id,
            UserSkillVerificationDB.skill_name.ilike(skill_name.strip()),
        )
        .first()
    )

    if not verification:
        raise HTTPException(
            status_code=404,
            detail="Skill verification record not found.",
        )

    db.delete(verification)
    db.commit()

    return {
        "message": "Skill verification deleted successfully."
    }
