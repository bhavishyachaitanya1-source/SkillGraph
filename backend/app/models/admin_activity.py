
from sqlalchemy import Column, Integer, String, DateTime, func

from app.database import Base


class AdminActivityDB(Base):
    __tablename__ = "admin_activities"

    id = Column(Integer, primary_key=True, index=True)

    # Administrator who performed the action
    actor_user_id = Column(Integer, nullable=False)
    actor_email = Column(String(255), nullable=False)

    # Account whose role was changed
    affected_user_id = Column(Integer, nullable=False)
    affected_email = Column(String(255), nullable=False)

    # Role before and after the change
    old_role = Column(String(20), nullable=False)
    new_role = Column(String(20), nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
