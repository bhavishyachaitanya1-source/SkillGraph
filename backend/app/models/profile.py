
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class UserProfileDB(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)

    # Link the profile to its login account
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=True
    )

    full_name = Column(String(150), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    education = Column(String(100), nullable=False)
    branch = Column(String(100), nullable=False)
    graduation_year = Column(Integer, nullable=False)
    target_role = Column(String(150), nullable=True)

    # Relationships
    user = relationship("UserDB")

    skills = relationship(
        "SkillDB",
        back_populates="profile",
        cascade="all, delete-orphan"
    )


class SkillDB(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), nullable=False)
    proficiency = Column(String(50), default="Beginner")

    profile_id = Column(
        Integer,
        ForeignKey("user_profiles.id"),
        nullable=False
    )

    profile = relationship(
        "UserProfileDB",
        back_populates="skills"
    )
