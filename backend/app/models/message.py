"""Message model for chat messages."""
import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional, Any

from sqlmodel import SQLModel, Field, Relationship, Column
from sqlalchemy import JSON

if TYPE_CHECKING:
    from app.models.conversation import Conversation


class Message(SQLModel, table=True):
    """Message model representing a single message in a conversation."""

    __tablename__ = "message"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    conversation_id: uuid.UUID = Field(
        foreign_key="conversation.id", index=True, nullable=False
    )
    role: str = Field(nullable=False, max_length=20)  # "user" or "assistant"
    content: str = Field(nullable=False)
    tool_calls: Optional[Any] = Field(default=None, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    conversation: "Conversation" = Relationship(back_populates="messages")
