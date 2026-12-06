
# Shared scoring logic used by Career Matcher and Skill Gap Analyzer.


SKILL_IMPORTANCE = {
    "Python": 1.5,
    "SQL": 1.5,
    "Machine Learning": 1.5,
    "Deep Learning": 1.5,
    "Artificial Intelligence": 1.5,
    "Natural Language Processing": 1.5,
    "React": 1.3,
    "FastAPI": 1.3,
    "Pandas": 1.3,
    "NumPy": 1.3,
    "Git": 1.0,
    "GitHub": 1.0
}


PROFICIENCY_SCORES = {
    "Beginner": 1,
    "Intermediate": 2,
    "Advanced": 3,
    "Expert": 4
}


def normalize_skill_name(name):
    return name.strip().lower()


def get_skill_importance(skill_name):
    return SKILL_IMPORTANCE.get(skill_name, 1.0)


def get_evidence_factor(confidence_score):
    confidence_score = max(
        0,
        min(100, confidence_score or 0)
    )

    return confidence_score / 100


def classify_skill_evidence(confidence_score):
    confidence_score = max(
        0,
        min(100, confidence_score or 0)
    )

    if confidence_score >= 80:
        return {
            "evidence_level": "Demonstrated",
            "evidence_description": (
                "Skill appears in an action-based resume statement."
            ),
            "verification_required": True
        }

    if confidence_score >= 50:
        return {
            "evidence_level": "Listed",
            "evidence_description": (
                "Skill is mentioned in the resume."
            ),
            "verification_required": True
        }

    if confidence_score > 0:
        return {
            "evidence_level": "Unclear",
            "evidence_description": (
                "The resume does not provide strong evidence "
                "of this skill."
            ),
            "verification_required": True
        }

    return {
        "evidence_level": "No Evidence",
        "evidence_description": (
            "No supporting resume evidence was found."
        ),
        "verification_required": True
    }

def calculate_skill_contribution(
    resume_skill,
    verification,
    required_proficiency
):
    required_score = PROFICIENCY_SCORES.get(
        required_proficiency
    )

    if not required_score:
        raise ValueError(
            f"Invalid required proficiency: {required_proficiency}"
        )

    confidence = (
        resume_skill.get("confidence_score", 0)
        if resume_skill else 0
    )

    confidence = max(0, min(100, confidence or 0))

    evidence_details = classify_skill_evidence(confidence)

    estimated_level = (
        resume_skill.get("proficiency")
        if resume_skill else None
    )

    # 1. User-confirmed proficiency has highest authority.
    if verification and verification.is_confirmed:
        user_level = verification.proficiency
        user_score = PROFICIENCY_SCORES.get(user_level)

        if not user_score:
            raise ValueError(
                f"Invalid user proficiency for "
                f"{verification.skill_name}: {user_level}"
            )

        proficiency_factor = min(
            user_score / required_score,
            1.0
        )

        return {
            "skill_match_score": round(
                proficiency_factor * 100, 2
            ),
            "user_proficiency": user_level,
            "estimated_proficiency": estimated_level,
            "proficiency_source": "User Confirmed",
            "proficiency_factor": round(proficiency_factor, 2),
            "self_confirmed": True,
            "user_evidence": verification.evidence,
            "status": (
                "Meets Requirement"
                if user_score >= required_score
                else "Below Required Proficiency"
            ),
            "evidence_details": evidence_details
        }

# 2. Resume-estimated proficiency is an estimate, not confirmation.
    if estimated_level:
        estimated_score = PROFICIENCY_SCORES.get(estimated_level)

        if not estimated_score:
            raise ValueError(
                f"Invalid resume-estimated proficiency: {estimated_level}"
            )

        proficiency_factor = min(
            estimated_score / required_score,
            1.0
        )

        # Evidence confidence remains independent of proficiency

        skill_match_score = proficiency_factor * 100

        return {
            "skill_match_score": round(skill_match_score, 2),
            "user_proficiency": None,
            "estimated_proficiency": estimated_level,
            "proficiency_source": "Resume Estimated",
            "proficiency_factor": round(proficiency_factor, 2),
            "self_confirmed": False,
            "status": (
                "Estimated Requirement Met"
                if estimated_score >= required_score
                else "Estimated Below Required Proficiency"
            ),
            "evidence_details": evidence_details
        }
    # 3. No proficiency available: retain existing evidence-only behavior.
    evidence_factor = get_evidence_factor(confidence)

    return {
        "skill_match_score": round(evidence_factor * 100, 2),
        "user_proficiency": None,
        "estimated_proficiency": None,
        "proficiency_source": "Not Available",
        "proficiency_factor": None,
        "self_confirmed": False,
        "status": (
            "Awaiting Confirmation"
            if resume_skill else "Missing"
        ),
        "evidence_details": evidence_details
    }

def calculate_weighted_match_score(skill_scores):
    """
    Calculate career match using skill importance
    and career relationship weights.
    """

    total_weight = 0.0
    achieved_weight = 0.0

    for item in skill_scores:

        importance_weight = get_skill_importance(
            item["skill"]
        )

        relationship_weight = item.get(
            "relationship_weight",
            1.0
        )

        weight = (
            importance_weight * relationship_weight
        )

        total_weight += weight

        achieved_weight += (
            weight * item["skill_match_score"] / 100
        )

    if total_weight == 0:
        return 0.0

    return round(
        achieved_weight / total_weight * 100,
        2
    )
