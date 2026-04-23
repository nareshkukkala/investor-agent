# backend/models.py
import uuid as _uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, JSON, types
from sqlalchemy.orm import relationship
from database import Base


class UUIDType(types.TypeDecorator):
    """Platform-independent UUID type.

    Uses String(36) storage, storing as a stringified hex value.
    Works with both PostgreSQL (native UUID) and SQLite (String).
    """
    impl = types.String(36)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        return str(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        return _uuid.UUID(value)


class User(Base):
    __tablename__ = "users"
    id = Column(UUIDType(), primary_key=True, default=_uuid.uuid4)
    email = Column(String, unique=True, nullable=False)
    name = Column(String, nullable=False)
    google_id = Column(String, unique=True, nullable=False)
    avatar_url = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    conversations = relationship("Conversation", back_populates="user", cascade="all, delete-orphan")
    form_results = relationship("FormResult", back_populates="user", cascade="all, delete-orphan")


class Conversation(Base):
    __tablename__ = "conversations"
    id = Column(UUIDType(), primary_key=True, default=_uuid.uuid4)
    user_id = Column(UUIDType(), ForeignKey("users.id"), nullable=False)
    agent_name = Column(String, nullable=False)
    title = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    user = relationship("User", back_populates="conversations")
    messages = relationship(
        "Message",
        back_populates="conversation",
        order_by="Message.created_at",
        cascade="all, delete-orphan",
    )


class Message(Base):
    __tablename__ = "messages"
    id = Column(UUIDType(), primary_key=True, default=_uuid.uuid4)
    conversation_id = Column(UUIDType(), ForeignKey("conversations.id"), nullable=False)
    role = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    conversation = relationship("Conversation", back_populates="messages")


class FormResult(Base):
    __tablename__ = "form_results"
    id = Column(UUIDType(), primary_key=True, default=_uuid.uuid4)
    user_id = Column(UUIDType(), ForeignKey("users.id"), nullable=False)
    agent_name = Column(String, nullable=False)
    input_data = Column(JSON, nullable=False)
    output_data = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    user = relationship("User", back_populates="form_results")
