# backend/models.py
import uuid as _uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, JSON, types, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.dialects.postgresql import JSONB as PGJSONB
from sqlalchemy.orm import relationship
from database import Base


def _utcnow():
    return datetime.now(timezone.utc)


class UUIDType(types.TypeDecorator):
    """Platform-independent UUID type.

    Uses native UUID on PostgreSQL and String(36) on SQLite.
    """
    impl = types.String(36)
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == "postgresql":
            return dialect.type_descriptor(PGUUID(as_uuid=True))
        return dialect.type_descriptor(types.String(36))

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if dialect.name == "postgresql":
            return value if isinstance(value, _uuid.UUID) else _uuid.UUID(str(value))
        return str(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        if isinstance(value, _uuid.UUID):
            return value
        return _uuid.UUID(str(value))


class JSONBType(types.TypeDecorator):
    """Uses JSONB on PostgreSQL, JSON on SQLite/other dialects."""
    impl = JSON
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == "postgresql":
            return dialect.type_descriptor(PGJSONB())
        return dialect.type_descriptor(JSON())


class User(Base):
    __tablename__ = "users"
    id = Column(UUIDType(), primary_key=True, default=_uuid.uuid4)
    email = Column(String, unique=True, nullable=False)
    name = Column(String, nullable=False)
    google_id = Column(String, unique=True, nullable=False)
    avatar_url = Column(String)
    created_at = Column(DateTime(timezone=True), default=_utcnow)
    conversations = relationship("Conversation", back_populates="user", cascade="all, delete-orphan")
    form_results = relationship("FormResult", back_populates="user", cascade="all, delete-orphan")


class Conversation(Base):
    __tablename__ = "conversations"
    id = Column(UUIDType(), primary_key=True, default=_uuid.uuid4)
    user_id = Column(UUIDType(), ForeignKey("users.id"), nullable=False)
    agent_name = Column(String, nullable=False)
    title = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow)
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
    created_at = Column(DateTime(timezone=True), default=_utcnow)
    conversation = relationship("Conversation", back_populates="messages")

    __table_args__ = (
        CheckConstraint("role IN ('user', 'assistant')", name="message_role_check"),
    )


class FormResult(Base):
    __tablename__ = "form_results"
    id = Column(UUIDType(), primary_key=True, default=_uuid.uuid4)
    user_id = Column(UUIDType(), ForeignKey("users.id"), nullable=False)
    agent_name = Column(String, nullable=False)
    input_data = Column(JSONBType(), nullable=False)
    output_data = Column(JSONBType())
    created_at = Column(DateTime(timezone=True), default=_utcnow)
    user = relationship("User", back_populates="form_results")
