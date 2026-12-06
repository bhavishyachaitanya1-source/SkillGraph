
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.learning_progress import LearningProgressDB


VALID_STATUSES = {
    "Not Started",
    "In Progress",
    "Completed"
}


# ---------------------------------------------------------
# INITIALIZE LEARNING PROGRESS
# ---------------------------------------------------------

def initialize_learning_progress(roadmap):
    """
    Convert roadmap skills into records ready for database storage.
    """

    progress = []

    for index, item in enumerate(roadmap, start=1):

        skill = item.get("skill")

        if not skill:
            continue

        estimated_hours = item.get(
            "estimated_learning_hours",
            item.get("estimated_hours", 0)
        )

        estimated_hours = int(estimated_hours or 0)

        if estimated_hours < 0:
            raise ValueError(
                f"Invalid learning hours for {skill}."
            )

        progress.append({
            "skill": skill,
            "step": item.get("step", index),
            "estimated_learning_hours": estimated_hours
        })

    return progress


# ---------------------------------------------------------
# SAVE LEARNING PROGRESS
# ---------------------------------------------------------

def save_learning_progress(
    user_id,
    resume_id,
    career_role,
    progress,
    db: Session
):
    """
    Save roadmap skills without resetting existing progress.
    Existing completed hours and timestamps are preserved.
    """

    saved_count = 0
    updated_count = 0

    try:

        for item in progress:

            skill = item["skill"]

            estimated_hours = int(
                item.get("estimated_learning_hours", 0)
            )

            if estimated_hours < 0:
                raise ValueError(
                    f"Invalid estimated hours for {skill}."
                )

            existing = (
                db.query(LearningProgressDB)
                .filter(
                    LearningProgressDB.user_id == user_id,
                    LearningProgressDB.resume_id == resume_id,
                    LearningProgressDB.career_role == career_role,
                    LearningProgressDB.skill == skill
                )
                .first()
            )

            if existing:

                if existing.completed_learning_hours > estimated_hours:
                    raise ValueError(
                        f"New estimated hours for {skill} are lower "
                        "than the hours already completed. "
                        "Existing progress has been preserved."
                    )

                existing.step = item.get(
                    "step",
                    existing.step
                )

                existing.estimated_learning_hours = estimated_hours

                updated_count += 1

            else:

                new_progress = LearningProgressDB(
                    user_id=user_id,
                    resume_id=resume_id,
                    career_role=career_role,
                    skill=skill,
                    step=item.get("step", saved_count + 1),
                    estimated_learning_hours=estimated_hours,
                    completed_learning_hours=0,
                    status="Not Started"
                )

                db.add(new_progress)

                saved_count += 1

        db.commit()

        return {
            "saved_skills": saved_count,
            "existing_skills_preserved": updated_count
        }

    except Exception:
        db.rollback()
        raise


# ---------------------------------------------------------
# GET SAVED LEARNING PROGRESS
# ---------------------------------------------------------

def get_saved_learning_progress(
    user_id,
    resume_id,
    career_role,
    db: Session
):
    """
    Retrieve saved progress and calculate overall statistics.
    """

    records = (
        db.query(LearningProgressDB)
        .filter(
            LearningProgressDB.user_id == user_id,
            LearningProgressDB.resume_id == resume_id,
            LearningProgressDB.career_role == career_role
        )
        .order_by(
            LearningProgressDB.step.asc(),
            LearningProgressDB.id.asc()
        )
        .all()
    )

    total_skills = len(records)

    completed_skills = sum(
        1 for record in records
        if record.status == "Completed"
    )

    in_progress_skills = sum(
        1 for record in records
        if record.status == "In Progress"
    )

    not_started_skills = sum(
        1 for record in records
        if record.status == "Not Started"
    )

    total_estimated_hours = sum(
        record.estimated_learning_hours
        for record in records
    )

    completed_learning_hours = sum(
        record.completed_learning_hours
        for record in records
    )

    remaining_learning_hours = max(
        0,
        total_estimated_hours - completed_learning_hours
    )

    progress_percentage = 0

    if total_estimated_hours > 0:

        progress_percentage = round(
            (
                completed_learning_hours
                / total_estimated_hours
            ) * 100,
            2
        )

    skills = []

    for record in records:

        skills.append({
            "step": record.step,
            "skill": record.skill,
            "estimated_learning_hours": (
                record.estimated_learning_hours
            ),
            "completed_learning_hours": (
                record.completed_learning_hours
            ),
            "status": record.status,
            "started_at": (
                record.started_at.isoformat()
                if record.started_at else None
            ),
            "completed_at": (
                record.completed_at.isoformat()
                if record.completed_at else None
            )
        })

    return {
        "summary": {
            "total_skills": total_skills,
            "completed_skills": completed_skills,
            "in_progress_skills": in_progress_skills,
            "not_started_skills": not_started_skills,
            "total_estimated_hours": total_estimated_hours,
            "completed_learning_hours": completed_learning_hours,
            "remaining_learning_hours": remaining_learning_hours,
            "progress_percentage": progress_percentage
        },
        "skills": skills
    }


# ---------------------------------------------------------
# UPDATE ONE SKILL'S SAVED PROGRESS
# ---------------------------------------------------------

def update_saved_skill_progress(
    user_id,
    resume_id,
    career_role,
    skill_name,
    status,
    db: Session,
    completed_hours=None
):
    """
    Update the status and completed hours of one skill.
    """

    if status not in VALID_STATUSES:

        raise ValueError(
            "Invalid status. Use Not Started, In Progress, "
            "or Completed."
        )

    record = (
        db.query(LearningProgressDB)
        .filter(
            LearningProgressDB.user_id == user_id,
            LearningProgressDB.resume_id == resume_id,
            LearningProgressDB.career_role == career_role,
            LearningProgressDB.skill == skill_name
        )
        .first()
    )

    if record is None:

        raise ValueError(
            f"Learning progress for {skill_name} was not found. "
            "Initialize the roadmap first."
        )

    if completed_hours is not None:

        if completed_hours < 0:

            raise ValueError(
                "Completed hours cannot be negative."
            )

        if completed_hours > record.estimated_learning_hours:

            raise ValueError(
                "Completed hours cannot exceed estimated learning hours."
            )

        record.completed_learning_hours = completed_hours

    if status == "Completed":

        if completed_hours is None:
            record.completed_learning_hours = (
                record.estimated_learning_hours
            )

        record.completed_at = datetime.now(timezone.utc)

        if record.started_at is None:
            record.started_at = record.completed_at

    elif status == "In Progress":

        record.completed_at = None

        if record.started_at is None:
            record.started_at = datetime.now(timezone.utc)

    elif status == "Not Started":

        record.completed_learning_hours = 0
        record.started_at = None
        record.completed_at = None

    record.status = status

    try:

        db.commit()
        db.refresh(record)

    except Exception:

        db.rollback()
        raise

    return {
        "skill": record.skill,
        "status": record.status,
        "estimated_learning_hours": (
            record.estimated_learning_hours
        ),
        "completed_learning_hours": (
            record.completed_learning_hours
        ),
        "started_at": (
            record.started_at.isoformat()
            if record.started_at else None
        ),
        "completed_at": (
            record.completed_at.isoformat()
            if record.completed_at else None
        )
    }
