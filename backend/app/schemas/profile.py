
from pydantic import BaseModel, EmailStr
from typing import Optional


class Skill(BaseModel):
    name: str
    proficiency: str = "Beginner"


class UserProfile(BaseModel):
    full_name: str
    email: str
    education: str
    branch: str
    graduation_year: int
    target_role: Optional[str] = None
    skills: list[Skill] = []
