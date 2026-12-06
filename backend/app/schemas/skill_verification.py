from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime


ALLOWED_PROFICIENCY = {
    "Beginner",
    "Intermediate",
    "Advanced",
    "Expert",
}


class SkillVerificationCreate(BaseModel):
    skill_name: str = Field(min_length=1, max_length=150)

    is_confirmed: bool = False

    proficiency: Optional[str] = None

    evidence: Optional[str] = Field(default=None, max_length=2000)

    @field_validator("skill_name")
    @classmethod
    def validate_skill_name(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Skill name cannot be empty.")

        return value

    @field_validator("proficiency")
    @classmethod
    def validate_proficiency(cls, value):
        if value is not None and value not in ALLOWED_PROFICIENCY:
            raise ValueError("Invalid proficiency level.")

        return value

    @field_validator("evidence")
    @classmethod
    def validate_evidence(cls, value):
        if value is not None:
            value = value.strip() or None

        return value


class SkillVerificationResponse(BaseModel):
    id: int
    user_id: int
    resume_id: int
    skill_name: str
    is_confirmed: bool
    proficiency: Optional[str] = None
    evidence: Optional[str] = None
    verification_status: str
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True
    }