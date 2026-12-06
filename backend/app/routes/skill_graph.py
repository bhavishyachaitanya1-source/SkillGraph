
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.resume import ResumeDB
from app.models.skill_verification import UserSkillVerificationDB
from app.services.knowledge_graph.graph_builder import build_skill_graph
from app.services.knowledge_graph.resume_graph import map_saved_resume_skills


router = APIRouter(
    prefix="/api/skill-graph",
    tags=["My Skill Graph"]
)


@router.get("/{resume_id}")
def get_personal_skill_graph(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    # 1. Verify that the resume exists and belongs to this user.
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

    if not resume.profile or resume.profile.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You do not have access to this resume."
        )

    try:
        # 2. Build the shared knowledge gr
        graph = build_skill_graph(db=db)

        # 3. Map this resume's extracted skills to the graph.
        resume_skill_mapping = map_saved_resume_skills(
            resume_id,
            db,
            user_id=current_user.id
        )

        # 4. Retrieve verification records for this user and resume.
        verifications = (
            db.query(UserSkillVerificationDB)
            .filter(
                UserSkillVerificationDB.user_id == current_user.id,
                UserSkillVerificationDB.resume_id == resume_id
            )
            .order_by(UserSkillVerificationDB.skill_name)
            .all()
        )

        verification_data = [
            {
                "skill_name": item.skill_name,
                "is_confirmed": item.is_confirmed,
                "proficiency": item.proficiency,
                "evidence": item.evidence,
                "verification_status": item.verification_status
            }
            for item in verifications
        ]

        # 5. Return global graph and personal resume information.
        return {
            "resume_id": resume_id,
            "graph": graph,
            "resume_skill_mapping": resume_skill_mapping,
            "verifications": verification_data,
            "summary": {
                "total_saved": resume_skill_mapping.get("total_saved", 0),
                "total_matched": resume_skill_mapping.get("total_matched", 0),
                "total_unmatched": resume_skill_mapping.get("total_unmatched", 0),
                "total_confirmed": sum(
                    1 for item in verifications if item.is_confirmed
                )
            }
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
