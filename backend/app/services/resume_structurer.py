
import re


# --------------------------------------------------
# COMMON HELPERS
# --------------------------------------------------

SECTION_NAMES = {
    "education",
    "education profile",
    "academic details",
    "projects",
    "academic projects",
    "personal projects",
    "experience",
    "work experience",
    "professional experience",
    "internship",
    "internships",
    "certifications",
    "certificates",
    "courses",
    "skills",
    "technical skills",
    "achievements",
    "publications",
    "languages",
    "hobbies",
    "interests"
}


def _clean_line(line: str) -> str:
    line = re.sub(r"\s+", " ", line)
    return line.strip(" \t-*|")


def _get_section(resume_text: str, section_names: set) -> str:
    """
    Extract text belonging to a labelled resume section.
    Stops when another recognized section begins.
    """

    lines = resume_text.splitlines()
    collecting = False
    collected = []

    for line in lines:
        cleaned = _clean_line(line)

        if not cleaned:
            if collecting:
                collected.append("")
            continue

        normalized = cleaned.lower().strip(": ")

        if normalized in SECTION_NAMES:
            if collecting:
                break

            if normalized in section_names:
                collecting = True

            continue

        if collecting:
            collected.append(cleaned)

    return "\n".join(collected).strip()


# --------------------------------------------------
# 1. EDUCATION EXTRACTION
# --------------------------------------------------

def extract_education(resume_text: str) -> dict:

    result = {
        "degree": None,
        "branch": None,
        "institution": None,
        "status": None,
        "graduation_year": None
    }

    if not resume_text or not resume_text.strip():
        return result

    education_section = _get_section(
        resume_text,
        {"education", "education profile", "academic details"}
    )

    # Prefer the actual Education section.
    source_text = education_section if education_section else resume_text

    degree_patterns = [
        r"\bB\.?\s*Tech\b",
        r"\bB\.?\s*E\b",
        r"\bB\.?\s*Sc\b",
        r"\bB\.?\s*C\.?\s*A\b",
        r"\bM\.?\s*Tech\b",
        r"\bM\.?\s*Sc\b",
        r"\bM\.?\s*C\.?\s*A\b",
        r"\bMBA\b",
        r"\bPh\.?\s*D\b"
    ]

    for pattern in degree_patterns:
        match = re.search(pattern, source_text, re.IGNORECASE)
        if match:
            result["degree"] = match.group(0)
            break

    branch_patterns = [
        r"\bComputer Science(?: and Engineering)?\b",
        r"\bArtificial Intelligence\b",
        r"\bInformation Technology\b",
        r"\bElectronics and Communication\b",
        r"\bElectrical Engineering\b",
        r"\bMechanical Engineering\b",
        r"\bCivil Engineering\b",
        r"\bData Science\b"
    ]

    for pattern in branch_patterns:
        match = re.search(pattern, source_text, re.IGNORECASE)
        if match:
            result["branch"] = match.group(0)
            break

    for line in source_text.splitlines():
        if re.search(
            r"\b(college|university|institute)\b",
            line,
            re.IGNORECASE
        ):
            institution = re.sub(r"\s+", " ", line).strip(" ,-|")

            if institution:
                result["institution"] = institution
                break

    if re.search(r"\bpursuing\b", source_text, re.IGNORECASE):
        result["status"] = "Pursuing"

    elif re.search(
        r"\b(completed|graduated)\b",
        source_text,
        re.IGNORECASE
    ):
        result["status"] = "Completed"

    year_match = re.search(r"\b(20[0-9]{2})\b", source_text)

    if year_match:
        result["graduation_year"] = int(year_match.group(1))

    return result


# --------------------------------------------------
# 2. PROJECT EXTRACTION
# --------------------------------------------------

def extract_projects(resume_text: str) -> list:

    projects = []

    if not resume_text or not resume_text.strip():
        return projects

    section = _get_section(
        resume_text,
        {"projects", "academic projects", "personal projects"}
    )

    if not section:
        return projects

    current_project = None
    expecting_tech_values = False

    for raw_line in section.splitlines():

        raw_line = raw_line.strip()

        if not raw_line:
            continue

        # Ignore PDF page markers.
        if re.match(
            r"^---\s*page\s+\d+\s*---$",
            raw_line,
            re.IGNORECASE
        ):
            continue

        # Detect bullets before cleaning.
        is_bullet = bool(
            re.match(r"^\s*(?:[-*•▪●]|â€¢|â–ª)\s+", raw_line)
        )

        line = _clean_line(raw_line)
        line = re.sub(r"^\d+[\).]\s*", "", line).strip()

        if not line:
            continue

        # Detect technology stack lines.
        tech_match = re.match(
            r"^(?:tech|technologies|technology stack|tech stack|tools used)\s*:\s*(.*)$",
            line,
            re.IGNORECASE
        )

        if tech_match:
            if current_project:
                tech_values = tech_match.group(1).strip()

                if tech_values:
                    current_project["description"] = (
                        current_project["description"]
                        + " Technologies: "
                        + tech_values
                    ).strip()
                else:
                    expecting_tech_values = True

            continue

        # Capture technology values on the following line.
        if expecting_tech_values:
            if current_project:
                current_project["description"] = (
                    current_project["description"]
                    + " Technologies: "
                    + line
                ).strip()

            expecting_tech_values = False
            continue

        # Ignore standalone labels.
        if re.match(
            r"^(skills|languages|frameworks|database|description|responsibilities)\s*:$",
            line,
            re.IGNORECASE
        ):
            continue

        # Bullet points belong to the current project's description.
        if is_bullet:
            line = re.sub(
                r"^(?:[-*•▪●]|â€¢|â–ª)\s*",
                "",
                line
            ).strip()

            if current_project:
                current_project["description"] = (
                    current_project["description"] + " " + line
                ).strip()

            continue

        # Join wrapped project titles.
        if (
            current_project
            and not current_project["description"]
            and len(line.split()) <= 5
            and len(current_project["title"]) < 130
        ):
            current_project["title"] += " " + line
            continue

        # Identify a new project heading.
        is_title = (
            len(line.split()) <= 15
            and len(line) <= 130
            and not line.endswith((".", ":", ";"))
            and not re.match(
                r"^(using|developed|implemented|worked|created|"
                r"responsible|designed|built|contributed|collaborated)\b",
                line,
                re.IGNORECASE
            )
        )

        if is_title:
            current_project = {
                "title": line,
                "description": ""
            }

            projects.append(current_project)

        elif current_project:
            current_project["description"] = (
                current_project["description"] + " " + line
            ).strip()

    # Remove empty project records.
    projects = [
        project for project in projects
        if project["title"] and project["description"]
    ]

    return projects


# --------------------------------------------------
# 3. EXPERIENCE EXTRACTION
# --------------------------------------------------

def extract_experience(resume_text: str) -> list:

    experience = []

    if not resume_text or not resume_text.strip():
        return experience

    section = _get_section(
        resume_text,
        {
            "experience",
            "work experience",
            "professional experience",
            "internship",
            "internships"
        }
    )

    if not section:
        return experience

    lines = [
        _clean_line(line)
        for line in section.splitlines()
        if _clean_line(line)
    ]

    current_item = None

    for line in lines:

        line = re.sub(r"^[*•▪-]\s*", "", line).strip()

        if not line:
            continue

        if len(line.split()) <= 10 and not line.endswith("."):

            current_item = {
                "role_or_organization": line,
                "description": ""
            }

            experience.append(current_item)

        elif current_item:

            current_item["description"] = (
                current_item["description"] + " " + line
            ).strip()

    return experience


# --------------------------------------------------
# 4. CERTIFICATION EXTRACTION
# --------------------------------------------------

def extract_certifications(resume_text: str) -> list:

    certifications = []

    if not resume_text or not resume_text.strip():
        return certifications

    section = _get_section(
        resume_text,
        {"certifications", "certificates", "courses"}
    )

    if not section:
        return certifications

    lines = [
        _clean_line(line)
        for line in section.splitlines()
        if _clean_line(line)
    ]

    for line in lines:

        line = re.sub(r"^[*•▪-]\s*", "", line).strip()

        if not line:
            continue

        # Split multiple certifications separated by semicolons.
        entries = re.split(r"\s*[;•]\s*", line)

        for entry in entries:
            entry = entry.strip(" ,|-")

            if len(entry) >= 3:
                certifications.append({
                    "name": entry
                })

    return certifications
