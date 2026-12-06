
from app.services.knowledge_graph.graph_builder import build_skill_graph

from app.services.knowledge_graph.resume_graph import map_saved_resume_skills

from app.models.skill_verification import UserSkillVerificationDB

from app.services.knowledge_graph.skill_scoring import (
    normalize_skill_name,
    get_skill_importance,
    get_evidence_factor,
    classify_skill_evidence,
    calculate_skill_contribution,
    calculate_weighted_match_score
)

from app.database import SessionLocal


def get_readiness_level(score):

    if score >= 85:
        return "Advanced"

    elif score >= 70:
        return "Intermediate"

    elif score >= 40:
        return "Developing"

    return "Beginner"


def generate_career_explanation(
    role,
    score,
    matched_skills,
    missing_skills
):

    strong_skills = [
        item["skill"]
        for item in matched_skills
        if item["confidence_score"] >= 80
    ]

    listed_skills = [
        item["skill"]
        for item in matched_skills
        if 50 <= item["confidence_score"] < 80
    ]

    below_requirement = [
        item["skill"]
        for item in matched_skills
        if item.get("status") in (
            "Below Required Proficiency",
            "Estimated Below Required Proficiency"
        )
    ]

    if score >= 85:
        opening = (
            f"{role} is a strong career match based on "
            "the available skill information."
        )

    elif score >= 70:
        opening = (
            f"{role} is a promising career direction."
        )

    elif score >= 40:
        opening = (
            f"{role} is a developing career direction "
            "with additional learning needed."
        )

    else:
        opening = (
            f"{role} currently requires substantial "
            "skill development."
        )

    explanation_parts = [opening]

    if strong_skills:
        explanation_parts.append(
            "Action-based resume evidence was found for: "
            + ", ".join(strong_skills)
            + "."
        )

    if listed_skills:
        explanation_parts.append(
            "These skills are listed in the resume but "
            "need stronger evidence: "
            + ", ".join(listed_skills)
            + "."
        )

    if below_requirement:
        explanation_parts.append(
            "Your selected proficiency is below the career "
            "requirement for: "
            + ", ".join(below_requirement)
            + "."
        )

    if missing_skills:
        explanation_parts.append(
            "Important skills to develop include: "
            + ", ".join(
                item["skill"] for item in missing_skills[:3]
            )
            + "."
        )

    return " ".join(explanation_parts)


def analyze_skill_gaps(
    resume_skills,
    career_roles,
    verifications=None
):

    verifications = verifications or []

    relationship_weights = {
        "REQUIRED_FOR": 1.0,
        "PREFERRED_FOR": 0.5,
        "OPTIONAL_FOR": 0.0
    }

    # Keep the strongest resume evidence for duplicate skills.
    resume_skill_map = {}

    for skill in resume_skills:

        skill_name = normalize_skill_name(
            skill["name"]
        )

        existing = resume_skill_map.get(skill_name)

        if (
            existing is None
            or skill.get("confidence_score", 0)
            > existing.get("confidence_score", 0)
        ):
            resume_skill_map[skill_name] = skill

    # Only confirmed records are used for proficiency matching.
    verification_map = {
        normalize_skill_name(item.skill_name): item
        for item in verifications
        if item.is_confirmed
    }

    all_career_gaps = []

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

        matched_skills = []
        missing_skills = []
        skill_scores = []

        total_required_skills = 0
        required_skills_present = 0

        for required_skill in required_skills:

            weight = get_skill_importance(
                required_skill
            )

            skill_name = normalize_skill_name(
                required_skill
            )

            resume_skill = resume_skill_map.get(
                skill_name
            )

            verification = verification_map.get(
                skill_name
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

            if relationship == "REQUIRED_FOR":
                total_required_skills += 1

            if relationship not in relationship_weights:
                raise ValueError(
                    f"Invalid relationship '{relationship}' "
                    f"for {role} -> {required_skill}"
                )

            relationship_weight = relationship_weights[
                relationship
            ]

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

            evidence_details = contribution[
                "evidence_details"
            ]

            if resume_skill or verification:

                if relationship == "REQUIRED_FOR":
                    required_skills_present += 1

                matched_skills.append({

                    "skill": required_skill,

                    "confidence_score": (
                        resume_skill.get("confidence_score", 0)
                        if resume_skill else 0
                    ),

                    "importance": weight,

                    "importance_level": (
                        "Critical" if weight >= 1.5
                        else "Important" if weight >= 1.3
                        else "Supporting"
                    ),

                    "required_proficiency": required_level,

                    "user_proficiency": contribution[
                        "user_proficiency"
                    ],

                    "estimated_proficiency": contribution[
                        "estimated_proficiency"
                    ],

                    "proficiency_source": contribution[
                        "proficiency_source"
                    ],

                    "self_confirmed": contribution[
                        "self_confirmed"
                    ],

                    "user_evidence": contribution.get(
                        "user_evidence"
                    ),

                    "proficiency_factor": contribution[
                        "proficiency_factor"
                    ],

                    "skill_match_score": skill_score,

                    "evidence_factor": get_evidence_factor(
                        resume_skill.get("confidence_score", 0)
                        if resume_skill else 0
                    ),

                    "evidence_level": evidence_details[
                        "evidence_level"
                    ],

                    "evidence_description": evidence_details[
                        "evidence_description"
                    ],

                    "verification_required": (
                        not contribution["self_confirmed"]
                    ),

                    "independent_validation_status": (
                        "Not independently assessed"
                        if contribution["self_confirmed"]
                        else "Awaiting user confirmation"
                    ),

                    "status": contribution["status"]

                })

            else:

                missing_skills.append({

                    "skill": required_skill,

                    "importance": weight,

                    "importance_level": (
                        "Critical" if weight >= 1.5
                        else "Important" if weight >= 1.3
                        else "Supporting"
                    ),

                    "required_proficiency": required_level,

                    "status": "Missing"

                })

        # Use exactly the same weighted scoring function as Career Matcher.
        weighted_score = calculate_weighted_match_score(
            skill_scores
        )

        missing_skills.sort(
            key=lambda item: item["importance"],
            reverse=True
        )

        readiness_level = get_readiness_level(
            weighted_score
        )

        explanation = generate_career_explanation(
            role,
            weighted_score,
            matched_skills,
            missing_skills
        )

        all_career_gaps.append({

            "career_role": role,

            "weighted_match_score": weighted_score,

            "readiness_level": readiness_level,

            "career_explanation": explanation,

            "matched_skills": matched_skills,

            "missing_skills": missing_skills,

            "total_required_skills": total_required_skills,

            "required_skills_present": required_skills_present,

            "required_skill_coverage_percent": round(
                (
                    required_skills_present
                    / total_required_skills
                ) * 100,
                2
            ) if total_required_skills else 0,

            "total_matched_skills": len(matched_skills),

            "total_missing_skills": len(missing_skills),

            # Only career-relevant matched skills can require verification.
            "skills_requiring_verification": [
                item["skill"]
                for item in matched_skills
                if item["verification_required"]
            ],

            "skills_below_required_proficiency": [
                item["skill"]
                for item in matched_skills
                if item["status"] in (
                    "Below Required Proficiency",
                    "Estimated Below Required Proficiency"
                )
            ],

            "priority_skills_to_learn": [
                item["skill"]
                for item in missing_skills
            ]

        })

    all_career_gaps.sort(
        key=lambda item: item["weighted_match_score"],
        reverse=True
    )

    return all_career_gaps


def generate_skill_gap_report(
    resume_id,
    db,
    user_id=None
):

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

    career_gaps = analyze_skill_gaps(
        resume_mapping["matched_skills"],
        graph["career_roles"],
        verifications
    )

    return {

        "resume_id": resume_id,

        "total_resume_skills": resume_mapping["total_matched"],

        "total_confirmed_skills": len(verifications),

        "career_skill_gap_analysis": career_gaps

    }


if __name__ == "__main__":

    db = SessionLocal()

    try:

        resume_id = 46

        report = generate_skill_gap_report(
            resume_id,
            db
        )

        print("\nSKILLGRAPH ENHANCED CAREER INTELLIGENCE")
        print("--------------------------------------")

        print("Resume ID:", report["resume_id"])

        print(
            "Total Resume Skills:",
            report["total_resume_skills"]
        )

        print(
            "Total Confirmed Skills:",
            report["total_confirmed_skills"]
        )

        for index, career in enumerate(
            report["career_skill_gap_analysis"],
            start=1
        ):

            print(
                f"\n{index}. {career['career_role']}"
            )

            print(
                "Weighted Match:",
                str(career["weighted_match_score"]) + "%"
            )

            print(
                "Readiness Level:",
                career["readiness_level"]
            )

            print(
                "Explanation:",
                career["career_explanation"]
            )

            print("\nMatched Skills:")

            for skill in career["matched_skills"]:

                print(
                    skill["skill"],
                    "| Resume Confidence:",
                    skill["confidence_score"],
                    "| Required:",
                    skill["required_proficiency"],
                    "| User Proficiency:",
                    skill["user_proficiency"],
                    "| Confirmed:",
                    skill["self_confirmed"],
                    "| Match:",
                    skill["skill_match_score"],
                    "| Status:",
                    skill["status"]
                )

            print(
                "\nMissing Skills:",
                [
                    item["skill"]
                    for item in career["missing_skills"]
                ]
            )

            print(
                "Skills Requiring Confirmation:",
                career["skills_requiring_verification"]
            )

            print(
                "Skills Below Required Proficiency:",
                career["skills_below_required_proficiency"]
            )

            print(
                "Priority Skills to Learn:",
                career["priority_skills_to_learn"]
            )

    except ValueError as error:

        print("Error:", error)

    finally:

        db.close()
