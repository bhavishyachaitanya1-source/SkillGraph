
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    func,
)

from app.database import Base


class UserSettingsDB(Base):
    __tablename__ = "user_settings"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )

    theme = Column(
        String(20),
        nullable=False,
        default="Light",
        server_default="Light",
    )

    learning_reminders = Column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )

    career_updates = Column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )

    profile_visibility = Column(
        String(20),
        nullable=False,
        default="Private",
        server_default="Private",
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
