# backend/schemas.py
from pydantic import BaseModel
from uuid import UUID
from datetime import datetime

class UserOut(BaseModel):
    id: UUID
    email: str
    name: str
    avatar_url: str | None

    model_config = {"from_attributes": True}

class MessageOut(BaseModel):
    id: UUID
    role: str
    content: str
    created_at: datetime

    model_config = {"from_attributes": True}

class ConversationOut(BaseModel):
    id: UUID
    agent_name: str
    title: str
    created_at: datetime

    model_config = {"from_attributes": True}

class FormResultOut(BaseModel):
    id: UUID
    agent_name: str
    input_data: dict
    output_data: dict | None
    created_at: datetime

    model_config = {"from_attributes": True}
