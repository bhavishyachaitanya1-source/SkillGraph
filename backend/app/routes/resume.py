from io import BytesIO
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from fastapi.responses import StreamingResponse
from io import BytesIO
import typing

from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

from fastapi.responses import StreamingResponse
from typing import Any, Optional, Literal
from pydantic import BaseModel, Field
import traceback
import uuid
from pathlib import Path

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    Depends,
    Form
)
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.profile import UserProfileDB
from app.models.resume import (
    ResumeDB,
    ResumeSkillDB,
    ResumeDocumentDB
)
from app.models.user import UserDB

from app.services.resume_parser import extract_resume_text
from app.services.resume_analyzer import extract_skills

from app.services.resume_structurer import (
    extract_education,
    extract_projects,
    extract_experience,
    extract_certifications
)

from app.dependencies import get_current_user


router = APIRouter(
    prefix="/api/resume",
    tags=["Resume Intelligence"]
)

UPLOAD_DIR = Path("uploads/resumes")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".docx"}
MAX_FILE_SIZE = 5 * 1024 * 1024


@router.get("/")
def list_uploaded_resumes(
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user)
):
    resumes = (
        db.query(ResumeDB)
        .join(UserProfileDB, ResumeDB.profile_id == UserProfileDB.id)
        .filter(UserProfileDB.user_id == current_user.id)
        .order_by(ResumeDB.uploaded_at.desc())
        .all()
    )

    return {
        "total": len(resumes),
        "resumes": [
            {
                "id": resume.id,
                "original_filename": resume.original_filename,
                "file_type": resume.file_type,
                "file_size_bytes": resume.file_size_bytes,
                "uploaded_at": (
                    resume.uploaded_at.isoformat()
                    if resume.uploaded_at else None
                ),
                "skill_count": len(resume.skills)
            }
            for resume in resumes
        ]
    }


@router.post("/upload")
async def upload_resume(
    profile_id: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user)
):

    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX resumes are supported."
        )

    file_path = None

    try:

        # 1. Verify profile ownership
        profile = db.query(UserProfileDB).filter(
            UserProfileDB.id == profile_id,
            UserProfileDB.user_id == current_user.id
        ).first()

        if not profile:
            raise HTTPException(
                status_code=404,
                detail="Profile not found."
            )

        # 2. Read and validate uploaded file
        file_content = await file.read(MAX_FILE_SIZE + 1)

        if not file_content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        if len(file_content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File size must not exceed 5 MB."
            )

        # 3. Generate unique filename
        safe_filename = f"{uuid.uuid4().hex}{extension}"
        file_path = UPLOAD_DIR / safe_filename

        with open(file_path, "wb") as uploaded_file:
            uploaded_file.write(file_content)

        # 4. Extract resume text
        extracted_text = extract_resume_text(str(file_path))

        if not extracted_text or not extracted_text.strip():
            raise HTTPException(
                status_code=422,
                detail="No readable text found in resume."
            )

        # 5. Analyze skills
        detected_skills = extract_skills(extracted_text)

        # 6. Extract structured resume information
        education = extract_education(extracted_text)

        projects = extract_projects(extracted_text)

        experience = extract_experience(extracted_text)

        certifications = extract_certifications(extracted_text)

        # 7. Save resume metadata
        resume_record = ResumeDB(
            profile_id=profile.id,

            original_filename=Path(
                file.filename or "resume"
            ).name,

            stored_filename=safe_filename,

            file_type=extension,

            file_size_bytes=len(file_content),

            education=education,

            projects=projects,

            experience=experience,

            certifications=certifications
        )

        db.add(resume_record)
        db.flush()

        # 8. Save detected skills and confidence scores
        for skill in detected_skills:

            skill_record = ResumeSkillDB(

                resume_id=resume_record.id,

                name=skill["name"],

                category=skill["category"],

                evidence_type=skill["evidence_type"],

                confidence_score=skill["confidence_score"],

                evidence=skill["evidence"],

                proficiency=skill["proficiency"],

                sub_skills=skill["sub_skills"]
            )

            db.add(skill_record)

        # 9. Commit database changes
        db.commit()

        db.refresh(resume_record)

        # 10. Return complete analysis
        return {

            "message": "Resume analyzed and saved successfully.",

            "resume_id": resume_record.id,

            "profile_id": profile.id,

            "original_filename": resume_record.original_filename,

            "total_skills_detected": len(detected_skills),

            "detected_skills": detected_skills,

            "structured_data": {

                "education": education,

                "projects": projects,

                "experience": experience,

                "certifications": certifications
            }
        }

    except HTTPException:

        db.rollback()

        if file_path and file_path.exists():
            file_path.unlink()

        raise

    except Exception as error:
        traceback.print_exc()

        db.rollback()

        if file_path and file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Unable to process and save resume."
        ) from error

    finally:

        await file.close()

@router.get("/{resume_id}/skills")
def get_resume_skills(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user)
):
    # Find the resume
    resume = (
        db.query(ResumeDB)
        .join(UserProfileDB, ResumeDB.profile_id == UserProfileDB.id)
        .filter(
            ResumeDB.id == resume_id,
            UserProfileDB.user_id == current_user.id
        )
        .first()
    )

    if not resume:
        raise HTTPException(
            status_code=404,
            detail="Resume not found or access denied."
        )

    # Retrieve extracted skills
    skills = (
        db.query(ResumeSkillDB)
        .filter(ResumeSkillDB.resume_id == resume_id)
        .order_by(ResumeSkillDB.name)
        .all()
    )

    return {
        "resume_id": resume_id,
        "total_skills": len(skills),
        "skills": [
            {
                "id": skill.id,
                "name": skill.name,
                "category": skill.category,
                "evidence_type": skill.evidence_type,
                "confidence_score": skill.confidence_score,
                "evidence": skill.evidence,
                "proficiency": skill.proficiency,
                "sub_skills": skill.sub_skills
            }
            for skill in skills
        ]
    }

# RESUME STUDIO API
# ==========================================

class ResumeDocumentInput(BaseModel):
    profile_id: int
    source_resume_id: Optional[int] = None
    title: str = "My Resume"
    template: Literal["india", "us"] = "india"

    contact: dict[str, Any] = Field(default_factory=dict)
    summary: str = ""

    education: list[dict[str, Any]] = Field(default_factory=list)
    projects: list[dict[str, Any]] = Field(default_factory=list)
    experience: list[dict[str, Any]] = Field(default_factory=list)
    certifications: list[dict[str, Any]] = Field(default_factory=list)
    skills: list[dict[str, Any]] = Field(default_factory=list)


class ResumeDocumentUpdate(BaseModel):
    title: Optional[str] = None
    template: Optional[Literal["india", "us"]] = None

    contact: Optional[dict[str, Any]] = None
    summary: Optional[str] = None

    education: Optional[list[dict[str, Any]]] = None
    projects: Optional[list[dict[str, Any]]] = None
    experience: Optional[list[dict[str, Any]]] = None
    certifications: Optional[list[dict[str, Any]]] = None
    skills: Optional[list[dict[str, Any]]] = None


def get_owned_resume_document(
    document_id: int,
    current_user: UserDB,
    db: Session
):
    document = (
        db.query(ResumeDocumentDB)
        .join(
            UserProfileDB,
            ResumeDocumentDB.profile_id == UserProfileDB.id
        )
        .filter(
            ResumeDocumentDB.id == document_id,
            UserProfileDB.user_id == current_user.id
        )
        .first()
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Resume document not found or access denied."
        )

    return document


def serialize_resume_document(document):
    return {
        "id": document.id,
        "profile_id": document.profile_id,
        "source_resume_id": document.source_resume_id,
        "title": document.title,
        "template": document.template,
        "contact": document.contact or {},
        "summary": document.summary or "",
        "education": document.education or [],
        "projects": document.projects or [],
        "experience": document.experience or [],
        "certifications": document.certifications or [],
        "skills": document.skills or [],
        "created_at": document.created_at,
        "updated_at": document.updated_at
    }


@router.post("/studio")
def create_resume_document(
    data: ResumeDocumentInput,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user)
):
    profile = (
        db.query(UserProfileDB)
        .filter(
            UserProfileDB.id == data.profile_id,
            UserProfileDB.user_id == current_user.id
        )
        .first()
    )

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Profile not found or access denied."
        )

    if data.source_resume_id is not None:
        source = (
            db.query(ResumeDB)
            .filter(
                ResumeDB.id == data.source_resume_id,
                ResumeDB.profile_id == profile.id
            )
            .first()
        )

        if not source:
            raise HTTPException(
                status_code=404,
                detail="Source resume not found."
            )

    document = ResumeDocumentDB(
        profile_id=profile.id,
        source_resume_id=data.source_resume_id,
        title=data.title,
        template=data.template,
        contact=data.contact,
        summary=data.summary,
        education=data.education,
        projects=data.projects,
        experience=data.experience,
        certifications=data.certifications,
        skills=data.skills
    )

    try:
        db.add(document)
        db.commit()
        db.refresh(document)

        return {
            "message": "Resume document created successfully.",
            "resume": serialize_resume_document(document)
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create resume document."
        )


@router.get("/studio")
def list_resume_documents(
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user)
):
    documents = (
        db.query(ResumeDocumentDB)
        .join(
            UserProfileDB,
            ResumeDocumentDB.profile_id == UserProfileDB.id
        )
        .filter(UserProfileDB.user_id == current_user.id)
        .order_by(ResumeDocumentDB.updated_at.desc())
        .all()
    )

    return {
        "total": len(documents),
        "resumes": [
            serialize_resume_document(document)
            for document in documents
        ]
    }


@router.get("/studio/{document_id}")
def get_resume_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user)
):
    document = get_owned_resume_document(
        document_id,
        current_user,
        db
    )

    return serialize_resume_document(document)


@router.put("/studio/{document_id}")
def update_resume_document(
    document_id: int,
    data: ResumeDocumentUpdate,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user)
):
    document = get_owned_resume_document(
        document_id,
        current_user,
        db
    )

    changes = data.model_dump(exclude_unset=True)

    for field, value in changes.items():
        setattr(document, field, value)

    try:
        db.commit()
        db.refresh(document)

        return {
            "message": "Resume document updated successfully.",
            "resume": serialize_resume_document(document)
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to update resume document."
        )


@router.delete("/studio/{document_id}")
def delete_resume_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user)
):
    document = get_owned_resume_document(
        document_id,
        current_user,
        db
    )

    try:
        db.delete(document)
        db.commit()

        return {
            "message": "Resume document deleted successfully."
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to delete resume document."
        )

def _resume_docx_fields(item):
    """
    Normalize resume data from both structured dictionaries
    and the description-only records created by the frontend.
    """
    if not isinstance(item, dict):
        return {"description": str(item)}

    fields = dict(item)
    raw = fields.get("description")

    if isinstance(raw, str):
        segments = raw.split(" | ")
        parsed = {}
        current_text_field = None

        for segment in segments:
            segment = segment.strip()

            if not segment:
                continue

            if ":" in segment:
                key, value = segment.split(":", 1)
                key = key.strip().lower().replace(" ", "_")
                value = value.strip()

                if key in (
                    "title", "degree", "name", "role",
                    "description", "details", "branch",
                    "institution", "graduation_year",
                    "organization", "company", "dates",
                    "technologies"
                ):
                    parsed[key] = value
                    current_text_field = key
                    continue

            if current_text_field == "title":
                parsed["title"] = (
                    parsed.get("title", "") + " | " + segment
                ).strip(" |")
            elif current_text_field == "description":
                parsed["description"] = (
                    parsed.get("description", "") + " | " + segment
                ).strip(" |")
            elif current_text_field:
                parsed[current_text_field] = (
                    parsed.get(current_text_field, "") + " | " + segment
                ).strip(" |")

        fields.pop("description", None)
        fields.update(parsed)

    return fields


def resume_section_items(document, heading, items):
    if not items:
        return

    if isinstance(items, (str, dict)):
        items = [items]

    heading_lower = heading.lower()

    section_heading = document.add_heading(heading, level=2)
    section_heading.paragraph_format.space_before = Pt(6)
    section_heading.paragraph_format.space_after = Pt(2)
    section_heading.paragraph_format.keep_with_next = True

    # Skills: compact, readable, comma-separated layout.
    if heading_lower in ("skills", "technical skills"):
        skills = []

        for item in items:
            if isinstance(item, dict):
                value = (
                    item.get("name")
                    or item.get("title")
                    or item.get("description")
                    or ""
                )
            else:
                value = item

            value = str(value).strip()

            if value and value not in skills:
                skills.append(value)

        if skills:
            paragraph = document.add_paragraph()
            paragraph.paragraph_format.space_after = Pt(3)
            paragraph.add_run("  •  ".join(skills))

        return

    for item in items:
        if not item:
            continue

        if isinstance(item, dict):
            fields = _resume_docx_fields(item)
        else:
            fields = _resume_docx_fields({
                "description": str(item)
            })

        if heading_lower == "education":
            degree = (
                fields.get("degree")
                or fields.get("title")
                or fields.get("name")
                or ""
            )
            branch = fields.get("branch", "")
            institution = fields.get("institution", "")
            year = fields.get("graduation_year", "")

            title = str(degree).strip()

            if branch:
                title = f"{title} — {branch}" if title else str(branch)

            if title:
                paragraph = document.add_paragraph()
                paragraph.paragraph_format.space_after = Pt(1)
                paragraph.paragraph_format.keep_with_next = True
                paragraph.add_run(title).bold = True

            details = [
                str(institution).strip(),
                str(year).strip()
            ]
            details = [value for value in details if value]

            if details:
                paragraph = document.add_paragraph(
                    " | ".join(details)
                )
                paragraph.paragraph_format.space_after = Pt(2)

            continue

        if heading_lower == "certifications":
            title = (
                fields.get("name")
                or fields.get("title")
                or fields.get("description")
                or fields.get("details")
                or ""
            )

            title = str(title).strip()

            if title:
                paragraph = document.add_paragraph()
                paragraph.paragraph_format.space_after = Pt(3)
                paragraph.add_run(title).bold = True

            continue

        if heading_lower == "projects":
            title = (
                fields.get("title")
                or fields.get("name")
                or fields.get("role")
                or ""
            )
            description = (
                fields.get("description")
                or fields.get("details")
                or ""
            )

            if title:
                paragraph = document.add_paragraph()
                paragraph.paragraph_format.space_before = Pt(2)
                paragraph.paragraph_format.space_after = Pt(1)
                paragraph.paragraph_format.keep_with_next = True
                paragraph.add_run(str(title)).bold = True

            if description:
                paragraph = document.add_paragraph(str(description))
                paragraph.paragraph_format.space_after = Pt(2)

            continue

        # Experience and other sections.
        title = (
            fields.get("role")
            or fields.get("title")
            or fields.get("name")
            or fields.get("company")
            or ""
        )
        description = (
            fields.get("description")
            or fields.get("details")
            or ""
        )

        if title:
            paragraph = document.add_paragraph()
            paragraph.paragraph_format.space_after = Pt(1)
            paragraph.paragraph_format.keep_with_next = True
            paragraph.add_run(str(title)).bold = True

        if description:
            paragraph = document.add_paragraph(str(description))
            paragraph.paragraph_format.space_after = Pt(2)

        excluded = {
            "title", "degree", "name", "role",
            "description", "details"
        }

        extra_details = [
            f"{key.replace('_', ' ').title()}: {value}"
            for key, value in fields.items()
            if key not in excluded
            and value is not None
            and not isinstance(value, (dict, list))
            and str(value).strip()
        ]

        if extra_details:
            paragraph = document.add_paragraph(
                " | ".join(extra_details)
            )
            paragraph.paragraph_format.space_after = Pt(2)


@router.get("/studio/{document_id}/download-docx")
def download_resume_docx(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: UserDB = Depends(get_current_user)
):
    resume = get_owned_resume_document(
        document_id,
        current_user,
        db
    )

    doc = Document()

    section = doc.sections[0]
    section.top_margin = Inches(0.55)
    section.bottom_margin = Inches(0.55)
    section.left_margin = Inches(0.65)
    section.right_margin = Inches(0.65)

    styles = doc.styles
    styles["Normal"].font.name = "Arial"
    styles["Normal"].font.size = Pt(9)
    styles["Normal"].paragraph_format.space_after = Pt(3)

    contact = resume.contact or {}
    name = contact.get("full_name") or resume.title

    heading = doc.add_heading(str(name), level=0)
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    heading.paragraph_format.space_after = Pt(3)

    heading.runs[0].font.name = "Arial"
    heading.runs[0].font.size = Pt(20)

    contact_fields = [
        contact.get("email"),
        contact.get("phone"),
        contact.get("location")
    ]

    contact_line = " | ".join(
        str(value) for value in contact_fields if value
    )

    if contact_line:
        paragraph = doc.add_paragraph(contact_line)
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.space_after = Pt(2)

    links = [
        contact.get("linkedin"),
        contact.get("github")
    ]

    links_line = " | ".join(
        str(value) for value in links if value
    )

    if links_line:
        paragraph = doc.add_paragraph(links_line)
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.space_after = Pt(5)

    if resume.summary:
        summary_heading = doc.add_heading(
            "Professional Summary", level=2
        )
        summary_heading.paragraph_format.space_before = Pt(7)
        summary_heading.paragraph_format.space_after = Pt(3)

        paragraph = doc.add_paragraph(str(resume.summary))
        paragraph.paragraph_format.space_after = Pt(2)

    resume_section_items(doc, "Technical Skills", resume.skills)
    resume_section_items(doc, "Education", resume.education)
    resume_section_items(doc, "Professional Experience", resume.experience)
    resume_section_items(doc, "Projects", resume.projects)
    resume_section_items(doc, "Certifications", resume.certifications)

    # Consistent heading appearance.
    for style_name in ("Heading 2",):
        style = doc.styles[style_name]
        style.font.name = "Arial"
        style.font.size = Pt(10)
        style.font.bold = True

    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type=(
            "application/vnd.openxmlformats-officedocument."
            "wordprocessingml.document"
        ),
        headers={
            "Content-Disposition": (
                f'attachment; filename="SkillGraph_Resume_{document_id}.docx"'
            )
        }
    )


