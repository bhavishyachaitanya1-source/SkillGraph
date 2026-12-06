
from app.services.knowledge_graph.graph_builder import build_skill_graph
from app.database import SessionLocal
from app.models.resume import ResumeDB, ResumeSkillDB


def map_resume_skills(resume_skills):
    graph = build_skill_graph()

    known_skills = {}

    # Register parent skills first.
    for skill, details in graph["skills"].items():
        known_skills[skill.lower()] = {
            "name": skill,
            "category": details["category"],
            "parent_skill": None,
            "career_roles": details["career_roles"]
        }

    # Register sub-skills without overwriting parent skills.
    for skill, details in graph["skills"].items():
        for sub_skill in details["sub_skills"]:
            known_skills.setdefault(sub_skill.lower(), {
                "name": sub_skill,
                "category": details["category"],
                "parent_skill": skill,
                "career_roles": details["career_roles"]
            })

    matched_skills = []
    unmatched_skills = []
    seen = set()

    for resume_skill in resume_skills:
        skill_name = resume_skill.get("name", "").strip()

        if not skill_name:
            continue

        normalized_name = skill_name.lower()

        if normalized_name in seen:
            continue

        seen.add(normalized_name)

        match = known_skills.get(normalized_name)

        if match:
            matched_skills.append({
                "name": match["name"],
                "category": match["category"],
                "parent_skill": match["parent_skill"],
                "career_roles": match["career_roles"],
                "evidence_type": resume_skill.get(
                    "evidence_type", "Unclear"
                ),
                "confidence_score": resume_skill.get(
                    "confidence_score", 0
                ),
                "proficiency": resume_skill.get("proficiency"),
            })
        else:
            unmatched_skills.append(skill_name)

    return {
        "matched_skills": matched_skills,
        "unmatched_skills": unmatched_skills,
        "total_matched": len(matched_skills),
        "total_unmatched": len(unmatched_skills)
    }


def map_saved_resume_skills(resume_id, db, user_id=None):
    resume = db.query(ResumeDB).filter(
        ResumeDB.id == resume_id
    ).first()

    if not resume:
        raise ValueError(f"Resume ID {resume_id} was not found.")

    if user_id is not None:
        if not resume.profile or resume.profile.user_id != user_id:
            raise PermissionError("You do not have access to this resume.")

    saved_skills = db.query(ResumeSkillDB).filter(
        ResumeSkillDB.resume_id == resume_id
    ).all()

    resume_skills = [
        {
            "name": skill.name,
            "evidence_type": skill.evidence_type,
            "confidence_score": skill.confidence_score,
            "proficiency": skill.proficiency
            
        }
        for skill in saved_skills
    ]

    result = map_resume_skills(resume_skills)

    result["resume_id"] = resume_id
    result["total_saved"] = len(saved_skills)

    return result


if __name__ == "__main__":
    db = SessionLocal()

    try:
        resume_id = 46

        result = map_saved_resume_skills(resume_id, db)

        print("REAL RESUME KNOWLEDGE GRAPH MAPPING")
        print("-----------------------------------")
        print("Resume ID:", result["resume_id"])
        print("Total saved skills:", result["total_saved"])
        print("Matched skills:", result["total_matched"])
        print("Unmatched skills:", result["total_unmatched"])

        print("\nMATCHED SKILLS:")

        for skill in result["matched_skills"]:
            print(
                skill["name"],
                "| Category:", skill["category"],
                "| Parent:", skill["parent_skill"],
                "| Evidence:", skill["evidence_type"],
                "| Confidence:", skill["confidence_score"]
            )

        print("\nUNMATCHED SKILLS:")
        print(result["unmatched_skills"])

    except ValueError as error:
        print("Error:", error)

    finally:
        db.close()
