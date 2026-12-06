
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.profile import UserProfile
from app.models.profile import UserProfileDB, SkillDB
from app.models.user import UserDB
from app.dependencies import get_current_user

router = APIRouter(
    prefix="/api/profile",
    tags=["User Profile"]
)


@router.post("/")
def create_profile(
    profile: UserProfile,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user)
):
    # Ensure the profile email matches the login account
    if profile.email.lower() != current_user.email.lower():
        raise HTTPException(
            status_code=400,
            detail="Profile email must match your registered account email."
        )

    # Check whether this account already has a profile
    existing_profile = db.query(UserProfileDB).filter(
        UserProfileDB.user_id == current_user.id
    ).first()

    if existing_profile:
        raise HTTPException(
            status_code=409,
            detail="You already have a profile."
        )

    # Check whether the email is already used
    existing_email = db.query(UserProfileDB).filter(
        UserProfileDB.email == profile.email
    ).first()

    if existing_email:
        raise HTTPException(
            status_code=409,
            detail="Profile with this email already exists."
        )

    db_profile = UserProfileDB(
        user_id=current_user.id,
        full_name=profile.full_name,
        email=current_user.email,
        education=profile.education,
        branch=profile.branch,
        graduation_year=profile.graduation_year,
        target_role=profile.target_role,
        skills=[
            SkillDB(
                name=skill.name,
                proficiency=skill.proficiency
            )
            for skill in profile.skills
        ]
    )

    try:
        db.add(db_profile)
        db.commit()
        db.refresh(db_profile)

        return {
            "message": "Profile created successfully",
            "profile": {
                "id": db_profile.id,
                "full_name": db_profile.full_name,
                "email": db_profile.email,
                "education": db_profile.education,
                "branch": db_profile.branch,
                "graduation_year": db_profile.graduation_year,
                "target_role": db_profile.target_role,
                "skills": [
                    {
                        "name": skill.name,
                        "proficiency": skill.proficiency
                    }
                    for skill in db_profile.skills
                ]
            }
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create profile."
        )


@router.get("/")
def get_profiles(
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user)
):
    # Return only the logged-in user's profile
    profile = db.query(UserProfileDB).filter(
        UserProfileDB.user_id == current_user.id
    ).first()

    if not profile:
        return {
            "total_profiles": 0,
            "profiles": []
        }

    return {
        "total_profiles": 1,
        "profiles": [
            {
                "id": profile.id,
                "full_name": profile.full_name,
                "email": profile.email,
                "education": profile.education,
                "branch": profile.branch,
                "graduation_year": profile.graduation_year,
                "target_role": profile.target_role,
                "skills": [
                    {
                        "name": skill.name,
                        "proficiency": skill.proficiency
                    }
                    for skill in profile.skills
                ]
            }
        ]
    }


@router.put("/{profile_id}")
def update_profile(
    profile_id: int,
    profile: UserProfile,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user)
):
    # Find only the logged-in user's profile
    db_profile = db.query(UserProfileDB).filter(
        UserProfileDB.id == profile_id,
        UserProfileDB.user_id == current_user.id
    ).first()

    if not db_profile:
        raise HTTPException(
            status_code=404,
            detail="Profile not found."
        )

    if profile.email.lower() != current_user.email.lower():
        raise HTTPException(
            status_code=400,
            detail="Profile email must match your registered account email."
        )

    try:
        db_profile.full_name = profile.full_name
        db_profile.email = current_user.email
        db_profile.education = profile.education
        db_profile.branch = profile.branch
        db_profile.graduation_year = profile.graduation_year
        db_profile.target_role = profile.target_role

        db_profile.skills.clear()

        for skill in profile.skills:
            db_profile.skills.append(
                SkillDB(
                    name=skill.name,
                    proficiency=skill.proficiency
                )
            )

        db.commit()
        db.refresh(db_profile)

        return {
            "message": "Profile updated successfully",
            "profile_id": db_profile.id
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to update profile."
        )
