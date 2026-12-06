
from sqlalchemy import Column, Integer, String
from app.database import Base


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(150), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    education = Column(String(150), nullable=False)
    branch = Column(String(100), nullable=False)
    graduation_year = Column(Integer, nullable=False)
    target_role = Column(String(150), nullable=True)
