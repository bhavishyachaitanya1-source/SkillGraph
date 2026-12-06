
from app.services.knowledge_graph.skill_gap_analyzer import (
    generate_skill_gap_report
)

from app.services.knowledge_graph.resume_graph import (
    map_saved_resume_skills
)

from app.database import SessionLocal


# Estimated learning hours.
# These are planning estimates, not guaranteed durations.

SKILL_LEARNING_HOURS = {
    "Python": 30,
    "SQL": 20,
    "Git": 8,
    "GitHub": 6,
    "Machine Learning": 40,
    "Deep Learning": 50,
    "Natural Language Processing": 35,
    "Artificial Intelligence": 25,
    "NumPy": 12,
    "Pandas": 15,
    "Data Analysis": 20,
    "Data Visualization": 15,
    "React": 30,
    "FastAPI": 20,
    "HTML": 10,
    "CSS": 15,
    "JavaScript": 30,
    "PostgreSQL": 15
}


# Prerequisites for learning particular skills.

SKILL_PREREQUISITES = {
    "Machine Learning": ["Python", "NumPy"],
    "Deep Learning": ["Python", "NumPy", "Machine Learning"],
    "Natural Language Processing": ["Python", "Machine Learning"],
    "Pandas": ["Python"],
    "Data Analysis": ["Python", "Pandas"],
    "Data Visualization": ["Python", "Pandas"],
    "React": ["HTML", "CSS", "JavaScript"],
    "FastAPI": ["Python"],
    "PostgreSQL": ["SQL"]
}


def generate_learning_roadmap(
    learning_targets,
    current_skills=None
):
    """
    Generate a prerequisite-aware learning roadmap.

    Existing skills are skipped as prerequisites.

    However, an existing skill is included when it is
    explicitly identified as a learning target because
    its proficiency is below the career requirement.
    """

    if current_skills is None:
        current_skills = []

    current_skill_lookup = {
        skill.strip().lower()
        for skill in current_skills
        if isinstance(skill, str)
    }

    # Normalize learning targets and their reasons.
    target_reason_lookup = {}

    for item in learning_targets:

        if isinstance(item, str):
            skill_name = item
            reason = "Missing skill"

        elif isinstance(item, dict):
            skill_name = item.get("skill")
            reason = item.get("learning_reason", "Missing skill")

        else:
            continue

        if not isinstance(skill_name, str) or not skill_name.strip():
            continue

        normalized_name = skill_name.strip().lower()

        target_reason_lookup[normalized_name] = reason

    target_lookup = set(target_reason_lookup.keys())

    ordered_skills = []
    added_skills = set()
    visiting_skills = set()

    # Use consistent skill names from the learning-hour dictionary.
    canonical_names = {
        skill.lower(): skill
        for skill in SKILL_LEARNING_HOURS
    }

    canonical_names.update({
        skill.lower(): skill
        for skill in SKILL_PREREQUISITES
    })

    def add_skill_with_prerequisites(skill_name):

        normalized_name = skill_name.strip().lower()

        canonical_name = canonical_names.get(
            normalized_name,
            skill_name.strip()
        )

        normalized_name = canonical_name.lower()

        is_learning_target = normalized_name in target_lookup

        # Skip existing skills unless they are explicit learning targets.
        if (
            normalized_name in current_skill_lookup
            and not is_learning_target
        ):
            return

        # Avoid duplicate roadmap entries.
        if normalized_name in added_skills:
            return

        # Prevent circular prerequisite relationships.
        if normalized_name in visiting_skills:
            raise ValueError(
                f"Circular prerequisite detected for: {canonical_name}"
            )

        visiting_skills.add(normalized_name)

        prerequisites = SKILL_PREREQUISITES.get(
            canonical_name,
            []
        )

        # Add prerequisites before dependent skills.
        for prerequisite in prerequisites:
            add_skill_with_prerequisites(prerequisite)

        visiting_skills.remove(normalized_name)

        added_skills.add(normalized_name)

        ordered_skills.append({
            "skill": canonical_name,
            "learning_reason": (
                target_reason_lookup.get(normalized_name)
                if is_learning_target
                else "Prerequisite"
            )
        })

    # Build the complete learning sequence.
    for normalized_name in target_reason_lookup:

        skill_name = canonical_names.get(
            normalized_name,
            normalized_name
        )

        add_skill_with_prerequisites(skill_name)

    roadmap = []

    for index, item in enumerate(ordered_skills, start=1):

        skill_name = item["skill"]

        learning_hours = SKILL_LEARNING_HOURS.get(
            skill_name,
            15
        )

        prerequisites = SKILL_PREREQUISITES.get(
            skill_name,
            []
        )

        roadmap.append({
            "step": index,
            "skill": skill_name,
            "estimated_learning_hours": learning_hours,
            "prerequisites": prerequisites,
            "learning_reason": item["learning_reason"],
            "priority": "High" if index <= 2 else "Medium",
            "status": "Not Started"
        })

    total_hours = sum(
        item["estimated_learning_hours"]
        for item in roadmap
    )

    return {
        "total_missing_skills": len(roadmap),
        "total_learning_skills": len(roadmap),
        "total_estimated_hours": total_hours,
        "learning_steps": roadmap
    }


def generate_career_roadmap(
    resume_id,
    career_role,
    db,
    user_id=None
):
    # Generate career skill gap analysis.
    report = generate_skill_gap_report(
    resume_id,
    db,
    user_id=user_id
)

    career_reports = report["career_skill_gap_analysis"]

    selected_career = next(
        (
            career
            for career in career_reports
            if career["career_role"].lower() == career_role.lower()
        ),
        None
    )

    if selected_career is None:
        raise ValueError(
            f"Career role '{career_role}' was not found."
        )

    # Retrieve skills already saved from the resume.
    resume_mapping = map_saved_resume_skills(
        resume_id,
        db,
        user_id=user_id
    )

    current_skills = [
        skill["name"]
        for skill in resume_mapping["matched_skills"]
    ]

    # Start with skills missing for the selected career.
    learning_targets = []

    for item in selected_career.get("missing_skills", []):

        if isinstance(item, dict):
            learning_targets.append({
                "skill": item["skill"],
                "learning_reason": "Missing skill"
            })

        elif isinstance(item, str):
            learning_targets.append({
                "skill": item,
                "learning_reason": "Missing skill"
            })

    # Also include skills that exist on the resume
    # but are below the required career proficiency.
    for skill_name in selected_career.get(
        "skills_below_required_proficiency",
        []
    ):

        learning_targets.append({
            "skill": skill_name,
            "learning_reason": "Below required proficiency"
        })

    # Generate prerequisite-aware learning roadmap.
    roadmap = generate_learning_roadmap(
        learning_targets,
        current_skills
    )

    return {
        "resume_id": resume_id,
        "career_role": career_role,
        "current_match_score": selected_career[
            "weighted_match_score"
        ],
        "roadmap": roadmap
    }


if __name__ == "__main__":

    db = SessionLocal()

    try:

        resume_id = 46
        career_role = "AI Engineer"

        result = generate_career_roadmap(
            resume_id,
            career_role,
            db
        )

        print("\nSKILLGRAPH LEARNING ROADMAP")
        print("---------------------------")

        print("Resume ID:", result["resume_id"])
        print("Target Career:", result["career_role"])

        print(
            "Current Match:",
            str(result["current_match_score"]) + "%"
        )

        print(
            "Total Learning Skills:",
            result["roadmap"]["total_learning_skills"]
        )

        print(
            "Estimated Learning Hours:",
            result["roadmap"]["total_estimated_hours"]
        )

        print("\nLEARNING PLAN:")

        for step in result["roadmap"]["learning_steps"]:

            print(
                f"\nStep {step['step']}: {step['skill']}"
            )

            print(
                "Learning Reason:",
                step["learning_reason"]
            )

            print(
                "Estimated Hours:",
                step["estimated_learning_hours"]
            )

            print(
                "Prerequisites:",
                step["prerequisites"]
            )

            print("Priority:", step["priority"])

    except ValueError as error:
        print("Error:", error)

    finally:
        db.close()
