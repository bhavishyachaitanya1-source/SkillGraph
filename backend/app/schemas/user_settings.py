
from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class UserSettingsUpdate(BaseModel):
    theme: Literal["Light", "Dark"] = "Light"
    learning_reminders: bool = True
    career_updates: bool = True
    profile_visibility: Literal["Private", "Public"] = "Private"

class UserSettingsResponse(BaseModel):
    user_id: int
    email: str
    theme: Literal["Light", "Dark"]
    learning_reminders: bool
    career_updates: bool
    profile_visibility: Literal["Private", "Public"]
    updated_at: datetime
