
from app.services.knowledge_graph.graph_builder import (
    build_skill_graph
)
from app.services.knowledge_graph.gnn_inference import (
    load_gnn_inference
)

from app.services.knowledge_graph.skill_scoring import (
    calculate_skill_contribution,
    calculate_weighted_match_score,
    normalize_skill_name
)

from app.database import SessionLocal

from app.models.skill_verification import UserSkillVerificationDB
from app.services.knowledge_graph.resume_graph import (
    map_saved_resume_skills
)


def calculate_career_match(
    resume_skills,
    career_roles,
    verifications=None
):
    """
    Calculate career recommendations using:
    1. Resume skill evidence
    2. Confirmed user skill verification
    3. Required / Preferred / Optional relationships
    4. Skill proficiency matching
    """

    verifications = verifications or []

    # Keep the strongest resume evidence for duplicate skills.
    resume_skill_map = {}

    for skill in resume_skills:

        normalized_name = normalize_skill_name(
            skill["name"]
        )

        existing = resume_skill_map.get(
            normalized_name
        )

        if (
            existing is None
            or skill.get("confidence_score", 0)
            > existing.get("confidence_score", 0)
        ):
            resume_skill_map[normalized_name] = skill

    # Use only confirmed user skill records.
    verification_map = {
        normalize_skill_name(item.skill_name): item
        for item in verifications
        if item.is_confirmed
    }

    # Relationship weights.
    relationship_weights = {
        "REQUIRED_FOR": 1.0,
        "PREFERRED_FOR": 0.5,
        "OPTIONAL_FOR": 0.0
    }

    recommendations = []

    for role, role_details in career_roles.items():

        required_skills = role_details.get(
            "required_skills", []
        )

        skill_requirements = role_details.get(
            "skill_requirements", {}
        )

        skill_relationships = role_details.get(
            "skill_relationships", {}
        )

        if not required_skills:
            continue

        matched_skills = []
        missing_skills = []

        skills_meeting_requirement = []
        skills_below_requirement = []

        skill_details = []
        skill_scores = []

        total_required_skills = 0
        total_preferred_skills = 0
        total_optional_skills = 0
        total_required_skills_present = 0

        for required_skill in required_skills:

            normalized_name = normalize_skill_name(
                required_skill
            )

            resume_skill = resume_skill_map.get(
                normalized_name
            )

            verification = verification_map.get(
                normalized_name
            )

            required_level = skill_requirements.get(
                required_skill,
                "Intermediate"
            )

            metadata = skill_relationships.get(
                required_skill
            )

            if metadata is None:
                raise ValueError(
                    f"Missing relationship metadata: "
                    f"{role} -> {required_skill}"
                )

            relationship = metadata.get(
                "relationship",
                "REQUIRED_FOR"
            )

            if relationship not in relationship_weights:
                raise ValueError(
                    f"Invalid relationship '{relationship}' "
                    f"for {role} -> {required_skill}"
                )

            relationship_weight = relationship_weights[
                relationship
            ]

            if relationship == "REQUIRED_FOR":
                total_required_skills += 1

            elif relationship == "PREFERRED_FOR":
                total_preferred_skills += 1

            else:
                total_optional_skills += 1

            contribution = calculate_skill_contribution(
                resume_skill,
                verification,
                required_level
            )

            skill_score = contribution[
                "skill_match_score"
            ]

            skill_scores.append({
                "skill": required_skill,
                "skill_match_score": skill_score,
                "relationship_weight": relationship_weight
            })

            status = contribution["status"]

            user_level = contribution["user_proficiency"]

            is_confirmed = contribution["self_confirmed"]

            has_skill = bool(
                resume_skill or is_confirmed
            )
            if relationship == "REQUIRED_FOR" and has_skill:
                total_required_skills_present += 1

            if has_skill:
                matched_skills.append(required_skill)
            else:
                missing_skills.append(required_skill)

            if status in (
                "Meets Requirement",
                "Estimated Requirement Met"
            ):
                skills_meeting_requirement.append(
                    required_skill
                )

            elif status in (
                "Below Required Proficiency",
                "Estimated Below Required Proficiency"
            ):
                skills_below_requirement.append(
                    required_skill
                )

            skill_details.append({

                "skill": required_skill,

                "relationship": relationship,

                "relationship_weight": relationship_weight,

                "required_proficiency": required_level,

                "user_proficiency": user_level,

                "estimated_proficiency": (
                    contribution["estimated_proficiency"]
                ),

                "proficiency_source": (
                    contribution["proficiency_source"]
                ),

                "self_confirmed": is_confirmed,
                "user_evidence": contribution.get("user_evidence"),

                "resume_confidence": (
                    resume_skill.get("confidence_score", 0)
                    if resume_skill else 0
                ),

                "skill_match_score": skill_score,

                "status": status

            })

        # Calculate relationship-aware weighted match score.
        match_score = calculate_weighted_match_score(
            skill_scores
        )

        recommendations.append({

            "career_role": role,

            "match_score": match_score,

            "matched_skills": matched_skills,

            "missing_skills": missing_skills,

            "total_required_skills": total_required_skills,

            "total_preferred_skills": total_preferred_skills,

            "total_optional_skills": total_optional_skills,

            "total_matched_skills": len(matched_skills),

            "total_missing_skills": len(missing_skills),

            "total_required_skills_present": total_required_skills_present,
            "required_skills_present": total_required_skills_present,

"required_skill_coverage_percent": round(
    (
        total_required_skills_present
        / total_required_skills
    ) * 100,
    2
) if total_required_skills else 0,

            "skills_meeting_requirement": (
                skills_meeting_requirement
            ),

            "skills_below_requirement": (
                skills_below_requirement
            ),

            "skill_details": skill_details

        })

    # Highest matching careers first.
    recommendations.sort(
        key=lambda item: item["match_score"],
        reverse=True
    )

    return recommendations


def recommend_careers(
    resume_id,
    db,
    user_id=None
):
    """
    Generate career recommendations for a saved resume.
    """

    graph = build_skill_graph(db=db)

    resume_mapping = map_saved_resume_skills(
        resume_id,
        db,
        user_id=user_id
    )

    verifications = []

    if user_id is not None:

        verifications = (
            db.query(UserSkillVerificationDB)
            .filter(
                UserSkillVerificationDB.user_id == user_id,
                UserSkillVerificationDB.resume_id == resume_id,
                UserSkillVerificationDB.is_confirmed.is_(True)
            )
            .all()
        )

    recommendations = calculate_career_match(
        resume_mapping["matched_skills"],
        graph["career_roles"],
        verifications
    )
        # --------------------------------------------------
    # EXPERIMENTAL GNN SIGNAL
    # Does not modify weighted career match scores.
    # --------------------------------------------------

    resume_skill_names = [
        skill["name"]
        for skill in resume_mapping["matched_skills"]
    ]

    try:
        # Load the GNN only once per recommendation request.
        gnn_engine = load_gnn_inference(graph=graph)

        for recommendation in recommendations:

            try:
                predictions = (
                    gnn_engine.score_skills_for_career(
                        skill_names=resume_skill_names,
                        career_role=recommendation["career_role"]
                    )
                )

                recommendation["gnn_experimental"] = {
                    "available": True,
                    "production_ready": False,
                    "predictions": predictions
                }

            except Exception as error:
                recommendation["gnn_experimental"] = {
                    "available": False,
                    "production_ready": False,
                    "predictions": [],
                    "reason": str(error)
                }

    except Exception as error:

        # GNN failure must never interrupt existing recommendations.
        for recommendation in recommendations:
            recommendation["gnn_experimental"] = {
                "available": False,
                "production_ready": False,
                "predictions": [],
                "reason": str(error)
            }

    return {

        "resume_id": resume_id,

        "total_resume_skills": (
            resume_mapping["total_matched"]
        ),

        "total_confirmed_skills": len(verifications),

        "career_recommendations": recommendations

    }


if __name__ == "__main__":

    db = SessionLocal()

    try:

        resume_id = 46

        # Standalone diagnostic run without user verification.
        result = recommend_careers(
            resume_id,
            db
        )

        print("\nSKILLGRAPH CAREER RECOMMENDATIONS")
        print("--------------------------------")

        print(
            "Resume ID:",
            result["resume_id"]
        )

        print(
            "Total Resume Skills:",
            result["total_resume_skills"]
        )

        for index, career in enumerate(
            result["career_recommendations"],
            start=1
        ):

            print(
                f"\n{index}. {career['career_role']}"
            )

            print(
                "Weighted Match:",
                str(career["match_score"]) + "%"
            )

            print(
                "Required Skills:",
                career["total_required_skills"]
            )

            print(
                "Preferred Skills:",
                career["total_preferred_skills"]
            )

            print(
                "Optional Skills:",
                career["total_optional_skills"]
            )

            print(
                "Matched Skills:",
                career["matched_skills"]
            )

            print(
                "Missing Skills:",
                career["missing_skills"]
            )

            print(
                "Skills Meeting Requirement:",
                career["skills_meeting_requirement"]
            )

            print(
                "Skills Below Requirement:",
                career["skills_below_requirement"]
            )

    except ValueError as error:

        print("Error:", error)

    finally:

        db.close()
