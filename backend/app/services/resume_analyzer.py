
import re


# --------------------------------------------------
# SKILL KNOWLEDGE BASE
# --------------------------------------------------

SKILL_DICTIONARY = {

    "Python": {
        "aliases": ["python"],
        "category": "Technical",
        "sub_skills": ["Python Programming", "Scripting", "Automation"]
    },

    "Java": {
        "aliases": ["java"],
        "category": "Technical",
        "sub_skills": ["Object-Oriented Programming", "Java Programming"]
    },

    "C": {
        "aliases": ["c programming"],
        "category": "Technical",
        "sub_skills": ["Procedural Programming"]
    },

    "C++": {
        "aliases": ["c++"],
        "category": "Technical",
        "sub_skills": ["Object-Oriented Programming"]
    },

    "JavaScript": {
        "aliases": ["javascript", "js"],
        "category": "Technical",
        "sub_skills": ["Web Development", "DOM Manipulation"]
    },

    "TypeScript": {
        "aliases": ["typescript"],
        "category": "Technical",
        "sub_skills": ["Web Development", "Type Safety"]
    },

    "SQL": {
        "aliases": ["sql", "structured query language"],
        "category": "Database",
        "sub_skills": ["Database Queries", "Data Retrieval"]
    },

    "HTML": {
        "aliases": ["html"],
        "category": "Technical",
        "sub_skills": ["Web Development", "Web Structure"]
    },

    "CSS": {
        "aliases": ["css"],
        "category": "Technical",
        "sub_skills": ["Web Design", "Responsive Design"]
    },

    "React": {
        "aliases": ["react", "react.js"],
        "category": "Technical",
        "sub_skills": ["Frontend Development", "Component Development"]
    },

    "Node.js": {
        "aliases": ["node.js", "nodejs"],
        "category": "Technical",
        "sub_skills": ["Backend Development", "Server-side JavaScript"]
    },

    "FastAPI": {
        "aliases": ["fastapi"],
        "category": "Technical",
        "sub_skills": ["API Development", "Backend Development"]
    },

    "Machine Learning": {
        "aliases": ["machine learning", "ml"],
        "category": "AI & Data",
        "sub_skills": ["Supervised Learning", "Unsupervised Learning"]
    },

    "Deep Learning": {
        "aliases": ["deep learning"],
        "category": "AI & Data",
        "sub_skills": ["Neural Networks", "Model Training"]
    },

    "Artificial Intelligence": {
        "aliases": ["artificial intelligence"],
        "category": "AI & Data",
        "sub_skills": ["Machine Learning", "Intelligent Systems"]
    },

    "Data Science": {
        "aliases": ["data science"],
        "category": "AI & Data",
        "sub_skills": ["Data Analysis", "Data Modeling"]
    },

    "Data Analysis": {
        "aliases": ["data analysis"],
        "category": "AI & Data",
        "sub_skills": ["Data Interpretation", "Data Cleaning"]
    },

    "Pandas": {
        "aliases": ["pandas"],
        "category": "AI & Data",
        "sub_skills": ["Data Manipulation"]
    },

    "NumPy": {
        "aliases": ["numpy"],
        "category": "AI & Data",
        "sub_skills": ["Numerical Computing"]
    },

    "TensorFlow": {
        "aliases": ["tensorflow"],
        "category": "AI & Data",
        "sub_skills": ["Deep Learning"]
    },

    "PyTorch": {
        "aliases": ["pytorch"],
        "category": "AI & Data",
        "sub_skills": ["Deep Learning", "Tensor Computation"]
    },

    "Git": {
        "aliases": ["git"],
        "category": "Developer Tools",
        "sub_skills": ["Version Control"]
    },

    "GitHub": {
        "aliases": ["github"],
        "category": "Developer Tools",
        "sub_skills": ["Code Collaboration", "Repository Management"]
    },

    "PostgreSQL": {
        "aliases": ["postgresql"],
        "category": "Database",
        "sub_skills": ["Relational Database", "SQL Queries"]
    },

    "MySQL": {
        "aliases": ["mysql"],
        "category": "Database",
        "sub_skills": ["Relational Database"]
    },

    "MongoDB": {
        "aliases": ["mongodb"],
        "category": "Database",
        "sub_skills": ["NoSQL Database"]
    },

    "Presentation Skills": {
        "aliases": ["presentation skills"],
        "category": "Soft Skill",
        "sub_skills": ["Public Communication"]
    },

    "Time Management": {
        "aliases": ["time management"],
        "category": "Soft Skill",
        "sub_skills": ["Task Planning"]
    },

    "Communication": {
        "aliases": ["communication skills", "communication"],
        "category": "Soft Skill",
        "sub_skills": ["Verbal Communication", "Written Communication"]
    },

    "Problem Solving": {
        "aliases": ["problem solving"],
        "category": "Soft Skill",
        "sub_skills": ["Analytical Thinking"]
    },

    "Teamwork": {
        "aliases": ["teamwork", "team work"],
        "category": "Soft Skill",
        "sub_skills": ["Collaboration"]
    },

    "Public Speaking": {
        "aliases": ["public speaking"],
        "category": "Soft Skill",
        "sub_skills": ["Verbal Communication"]
    },

    "Decision Making": {
        "aliases": ["decision making"],
        "category": "Soft Skill",
        "sub_skills": ["Critical Thinking"]
    },

    "Research Skills": {
        "aliases": ["research skills"],
        "category": "Soft Skill",
        "sub_skills": ["Information Analysis"]
    },

    "English": {
        "aliases": ["english"],
        "category": "Language",
        "sub_skills": ["Reading", "Writing", "Speaking"]
    }
}



# --------------------------------------------------
# SECTION DETECTION
# --------------------------------------------------

SKILL_SECTION_HEADERS = {
    "skills",
    "technical skills",
    "key skills",
    "core skills",
    "programming skills",
    "technical expertise",
    "areas of expertise"
}

PROJECT_SECTION_HEADERS = {
    "projects",
    "academic projects",
    "personal projects",
    "key projects"
}

CERTIFICATION_SECTION_HEADERS = {
    "certifications",
    "certificates",
    "courses",
    "training"
}

OTHER_SECTION_HEADERS = {
    "education",
    "experience",
    "work experience",
    "professional experience",
    "internship",
    "internships",
    "achievements",
    "publications",
    "languages",
    "interests",
    "hobbies"
}

SUMMARY_SECTION_HEADERS = {
    "summary",
    "professional summary",
    "profile",
    "career objective",
    "objective",
    "professional objective",
    "about me"
}


def normalize_header(line: str) -> str:
    return re.sub(r"\s+", " ", line).strip().lower().strip(": ")


def get_line_section(line: str, current_section: str) -> str:
    normalized = normalize_header(line)

    if normalized in SKILL_SECTION_HEADERS:
        return "skills"

    if normalized in PROJECT_SECTION_HEADERS:
        return "projects"

    if normalized in CERTIFICATION_SECTION_HEADERS:
        return "certifications"

    if normalized in OTHER_SECTION_HEADERS:
        return "other"

    if normalized in SUMMARY_SECTION_HEADERS:
        return "summary"

    return current_section


# --------------------------------------------------
# SKILL MATCHING
# --------------------------------------------------

def find_skill_matches(line: str, aliases: list) -> bool:
    for alias in aliases:
        pattern = (
            r"(?<![a-zA-Z0-9])"
            + re.escape(alias)
            + r"(?![a-zA-Z0-9])"
        )

        if re.search(pattern, line, re.IGNORECASE):
            return True

    return False


def get_skill_positions(line: str, aliases: list) -> list:
    positions = []

    for alias in aliases:
        pattern = (
            r"(?<![a-zA-Z0-9])"
            + re.escape(alias)
            + r"(?![a-zA-Z0-9])"
        )

        for match in re.finditer(pattern, line, re.IGNORECASE):
            positions.append(match.start())

    return sorted(set(positions))


# --------------------------------------------------
# EVIDENCE CLASSIFICATION
# --------------------------------------------------

ACTION_VERBS = {
    "developed",
    "built",
    "implemented",
    "designed",
    "created",
    "used",
    "utilized",
    "programmed",
    "trained",
    "analyzed",
    "deployed",
    "maintained",
    "managed",
    "integrated",
    "configured",
    "tested",
    "engineered",
    "processed",
    "constructed",
    "contributed",
    "collaborated",
    "automated",
    "generated",
    "performed",
    "presented",
    "presenting",
    "delivered",
    "facilitated",
    "discussed",
    "spoke",
    "organized",
    "coordinated",
    "created",
    "applied",
    "evaluated",
    "optimized",
    "executed",
    "solved",
    "maintained",
    "deployed",
    "researched",
    "published"
}

SELF_DESCRIPTION_PHRASES = {
    "aspiring to",
    "motivated",
    "enthusiastic",
    "eager to",
    "ability to",
    "seeking",
    "growth mindset",
    "interested in",
    "passionate about",
    "looking forward to",
    "willing to learn",
    "keen to learn",
    "beginner in",
    "basic knowledge of",
    "familiar with"
}


def is_self_description(line: str) -> bool:
    lower_line = line.lower()

    return any(
        phrase in lower_line
        for phrase in SELF_DESCRIPTION_PHRASES
    )


def has_related_action(
    line: str,
    skill_aliases: list
) -> bool:
    """
    An action verb must occur before the skill mention
    and reasonably close to it.

    This prevents unrelated action verbs elsewhere
    in a sentence from proving every skill.
    """

    lower_line = line.lower()

    skill_positions = get_skill_positions(
        lower_line,
        skill_aliases
    )

    if not skill_positions:
        return False

    action_pattern = (
        r"\b(?:" +
        "|".join(
            re.escape(word)
            for word in ACTION_VERBS
        ) +
        r")\b"
    )

    action_positions = [
        match.start()
        for match in re.finditer(
            action_pattern,
            lower_line
        )
    ]

    for skill_position in skill_positions:

        preceding_text = lower_line[:skill_position]

        preceding_words = re.findall(
            r"\b[a-zA-Z]+\b",
            preceding_text
        )

        for action_position in action_positions:

            if action_position >= skill_position:
                continue

            words_between = len(
                re.findall(
                    r"\b[a-zA-Z]+\b",
                    lower_line[action_position:skill_position]
                )
            )

            if words_between <= 15:
                return True

    return False


def classify_evidence(
    line: str,
    section: str,
    skill_aliases: list
) -> str:

    if is_self_description(line):
        return "Unclear"

    if section == "skills":
        return "Listed"

    if section == "certifications":
        return "Listed"

    if section == "projects":

        if has_related_action(line, skill_aliases):
            return "Demonstrated"

        if "," in line:
            return "Listed"

        return "Unclear"

    if section == "experience":

        if has_related_action(line, skill_aliases):
            return "Demonstrated"

        return "Unclear"

    if section == "other":
        return "Unclear"

    if has_related_action(line, skill_aliases):
        return "Demonstrated"

    return "Unclear"


# --------------------------------------------------
# EVIDENCE CONFIDENCE SCORING
# --------------------------------------------------


def calculate_confidence(evidence_types: list[str]) -> int:
    """
    Confidence represents the strength of the available
    evidence classification, not the number of mentions.

    This is a heuristic score, not actual proficiency.
    """

    if not evidence_types:
        return 0

    base_scores = {
        "Demonstrated": 85,
        "Listed": 60,
        "Unclear": 30
    }

    valid_scores = [
        base_scores[item]
        for item in evidence_types
        if item in base_scores
    ]

    if not valid_scores:
        return 0

    return max(valid_scores)


def remove_urls(text):
    """
    Remove URLs from resume text.
    """
    text = re.sub(
        r"https?://\S+|www\.\S+",
        "",
        text,
        flags=re.IGNORECASE
    )

    return text.strip()

def estimate_proficiency(
    evidence: list[str],
    skill_aliases: list[str]
) -> str | None:
    """
    Estimate proficiency only when an explicit level
    is directly associated with the specific skill.

    Certification titles and unrelated level words
    must not influence proficiency.
    """

    skill_pattern = (
        r"(?<![a-zA-Z0-9])(?:"
        + "|".join(re.escape(alias) for alias in skill_aliases)
        + r")(?![a-zA-Z0-9])"
    )

    proficiency_patterns = {
        "Beginner": [
            rf"\bbeginner(?:[- ]level)?\s+(?:in|with|of)\s+{skill_pattern}",
            rf"\bbeginner(?:[- ]level)?\s+{skill_pattern}",
            rf"{skill_pattern}\s*(?:is|:|-)?\s*beginner\b",
            rf"\bbasic knowledge of\s+{skill_pattern}",
            rf"\bfundamentals of\s+{skill_pattern}",
            rf"\bfamiliar with\s+{skill_pattern}",
            rf"\bintroductory knowledge of\s+{skill_pattern}",
        ],
        "Intermediate": [
            rf"\bintermediate(?:[- ]level)?\s+(?:in|with|of)\s+{skill_pattern}",
            rf"\bintermediate(?:[- ]level)?\s+{skill_pattern}",
            rf"{skill_pattern}\s*(?:is|:|-)?\s*intermediate\b",
            rf"\bproficient in\s+{skill_pattern}",
            rf"\bworking knowledge of\s+{skill_pattern}",
            rf"\bhands-on experience (?:with|in)\s+{skill_pattern}",
        ],
        "Advanced": [
            rf"\badvanced(?:[- ]level)?\s+(?:in|with|of)\s+{skill_pattern}",
            rf"\badvanced(?:[- ]level)?\s+{skill_pattern}",
            rf"{skill_pattern}\s*(?:is|:|-)?\s*advanced\b",
            rf"\bhighly proficient in\s+{skill_pattern}",
            rf"\bextensive experience (?:with|in)\s+{skill_pattern}",
        ],
    }

    combined_text = " ".join(evidence).lower()

    detected_levels = []

    for level, patterns in proficiency_patterns.items():
        if any(
            re.search(pattern, combined_text, re.IGNORECASE)
            for pattern in patterns
        ):
            detected_levels.append(level)

    if len(detected_levels) != 1:
        return None

    return detected_levels[0]
def extract_skills(resume_text: str) -> list[dict]:

    if not resume_text or not resume_text.strip():
        return []

    extracted_skills = []

    lines = [
        line.strip()
        for line in resume_text.splitlines()
        if line.strip()
    ]

    line_sections = []

    current_section = "summary"

    for line in lines:

        detected_section = get_line_section(
            line,
            current_section
        )

        normalized = normalize_header(line)

        all_headers = (
            SKILL_SECTION_HEADERS
            | PROJECT_SECTION_HEADERS
            | CERTIFICATION_SECTION_HEADERS
            | OTHER_SECTION_HEADERS
            | SUMMARY_SECTION_HEADERS
        )

        if normalized in all_headers:
            current_section = detected_section
            continue

        line_sections.append(
            (line, current_section)
        )

    for skill_name, details in SKILL_DICTIONARY.items():

        evidence = []
        evidence_types = []
        proficiency_evidence = []

        for line, section in line_sections:

            clean_line = remove_urls(line)

            if not clean_line:
                continue

            if not find_skill_matches(
                clean_line,
                details["aliases"]
            ):
                continue

            if line in evidence:
                continue

            evidence.append(line)

            if section != "certifications":
                proficiency_evidence.append(line)

            evidence_types.append(
                classify_evidence(
                    clean_line,
                    section,
                    details["aliases"]
                )
            )

        if not evidence:
            continue

        if "Demonstrated" in evidence_types:
            final_evidence_type = "Demonstrated"

        elif "Listed" in evidence_types:
            final_evidence_type = "Listed"

        else:
            final_evidence_type = "Unclear"

        confidence_score = calculate_confidence(
            evidence_types
        )

        extracted_skills.append({

            "name": skill_name,

            "category": details["category"],

            "evidence": evidence,

            "evidence_type": final_evidence_type,

            "confidence_score": confidence_score,

            "proficiency": estimate_proficiency(
    proficiency_evidence,
    details["aliases"]
),

            "sub_skills": details["sub_skills"]

        })

    return extracted_skills
