
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_admin
from app.models.user import UserDB
from app.models.admin_activity import AdminActivityDB


router = APIRouter(
    prefix="/api/admin",
    tags=["Admin"]
)


class UserRoleUpdate(BaseModel):
    role: Literal["admin", "user"]


@router.get("/me")
def get_admin_details(
    current_user: UserDB = Depends(require_admin)
):
    return {
        "id": current_user.id,
        "email": current_user.email,
        "role": current_user.role
    }


@router.get("/overview")
def get_admin_overview(
    current_user: UserDB = Depends(require_admin),
    db: Session = Depends(get_db)
):
    total_users = db.query(UserDB).count()

    total_admins = db.query(UserDB).filter(
        UserDB.role == "admin"
    ).count()

    regular_users = db.query(UserDB).filter(
        UserDB.role == "user"
    ).count()

    return {
        "total_users": total_users,
        "total_admins": total_admins,
        "regular_users": regular_users
    }


@router.get("/users")
def get_registered_users(
    current_user: UserDB = Depends(require_admin),
    db: Session = Depends(get_db)
):
    users = db.query(UserDB).order_by(
        UserDB.created_at.desc()
    ).all()

    return [
        {
            "id": user.id,
            "email": user.email,
            "role": user.role,
            "created_at": (
                user.created_at.isoformat()
                if user.created_at else None
            )
        }
        for user in users
    ]


@router.get("/users/{user_id}")
def get_user_details(
    user_id: int,
    current_user: UserDB = Depends(require_admin),
    db: Session = Depends(get_db)
):
    user = db.query(UserDB).filter(
        UserDB.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User account not found."
        )

    return {
        "id": user.id,
        "email": user.email,
        "role": user.role,
        "created_at": (
            user.created_at.isoformat()
            if user.created_at else None
        )
    }


@router.patch("/users/{user_id}/role")
def update_user_role(
    user_id: int,
    role_data: UserRoleUpdate,
    current_user: UserDB = Depends(require_admin),
    db: Session = Depends(get_db)
):
    user = db.query(UserDB).filter(
        UserDB.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User account not found."
        )

    new_role = role_data.role
    old_role = user.role

    if user.id == current_user.id and new_role != "admin":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot remove your own administrator access."
        )

    if old_role == "admin" and new_role == "user":
        total_admins = db.query(UserDB).filter(
            UserDB.role == "admin"
        ).count()

        if total_admins <= 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The last administrator cannot be demoted."
            )

    # Record only actual role changes
    if old_role != new_role:
        activity = AdminActivityDB(
            actor_user_id=current_user.id,
            actor_email=current_user.email,
            affected_user_id=user.id,
            affected_email=user.email,
            old_role=old_role,
            new_role=new_role
        )

        db.add(activity)

        user.role = new_role

        try:
            db.commit()
            db.refresh(user)
        except Exception:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Unable to update user role and record activity."
            )

    return {
        "message": "User role updated successfully.",
        "user": {
            "id": user.id,
            "email": user.email,
            "role": user.role
        }
    }


@router.get("/activities")
def get_admin_activities(
    current_user: UserDB = Depends(require_admin),
    db: Session = Depends(get_db)
):
    activities = db.query(AdminActivityDB).order_by(
        AdminActivityDB.created_at.desc()
    ).limit(100).all()

    return [
        {
            "id": activity.id,
            "actor_user_id": activity.actor_user_id,
            "actor_email": activity.actor_email,
            "affected_user_id": activity.affected_user_id,
            "affected_email": activity.affected_email,
            "old_role": activity.old_role,
            "new_role": activity.new_role,
            "created_at": (
                activity.created_at.isoformat()
                if activity.created_at else None
            )
        }
        for activity in activities
    ]
