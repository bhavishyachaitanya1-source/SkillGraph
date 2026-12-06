
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import UserDB
from app.models.user_settings import UserSettingsDB
from app.schemas.user_settings import (
    UserSettingsUpdate,
    UserSettingsResponse,
)

router = APIRouter(
    prefix="/api/settings",
    tags=["User Settings"],
)


def get_or_create_settings(db: Session, user_id: int):
    settings = db.query(UserSettingsDB).filter(
        UserSettingsDB.user_id == user_id
    ).first()

    if settings is None:
        settings = UserSettingsDB(user_id=user_id)
        db.add(settings)
        db.commit()
        db.refresh(settings)

    return settings


@router.get("/", response_model=UserSettingsResponse)
def get_settings(
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user),
):
    try:
        settings = get_or_create_settings(db, current_user.id)

        return UserSettingsResponse(
            user_id=current_user.id,
            email=current_user.email,
            theme=settings.theme,
            learning_reminders=settings.learning_reminders,
            career_updates=settings.career_updates,
            profile_visibility=settings.profile_visibility,
            updated_at=settings.updated_at,
        )
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to load account settings.",
        )


@router.put("/", response_model=UserSettingsResponse)
def update_settings(
    data: UserSettingsUpdate,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user),
):
    try:
        settings = get_or_create_settings(db, current_user.id)

        settings.theme = data.theme
        settings.learning_reminders = data.learning_reminders
        settings.career_updates = data.career_updates
        settings.profile_visibility = data.profile_visibility

        db.commit()
        db.refresh(settings)

        return UserSettingsResponse(
            user_id=current_user.id,
	    email=current_user.email,
            theme=settings.theme,
            learning_reminders=settings.learning_reminders,
            career_updates=settings.career_updates,
            profile_visibility=settings.profile_visibility,
            updated_at=settings.updated_at,
        )
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to save account settings.",
        )
