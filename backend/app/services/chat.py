"""Chat service for conversation and message management."""
import uuid
from datetime import datetime
from typing import Optional, List, Any

from sqlmodel import Session, select

from app.models.conversation import Conversation
from app.models.message import Message


class ChatService:
    """Service for managing conversations and messages."""

    def __init__(self, session: Session):
        """Initialize chat service with database session."""
        self.session = session

    def get_or_create_conversation(
        self, user_id: uuid.UUID, conversation_id: Optional[uuid.UUID] = None
    ) -> tuple[Conversation, bool]:
        """
        Get existing conversation or create a new one.

        Args:
            user_id: The user's unique identifier
            conversation_id: Optional existing conversation ID

        Returns:
            Tuple of (Conversation, is_new) where is_new indicates if conversation was created

        Raises:
            ValueError: If conversation_id provided but not found or belongs to different user
        """
        if conversation_id:
            # Look up existing conversation
            statement = select(Conversation).where(Conversation.id == conversation_id)
            conversation = self.session.exec(statement).first()

            if not conversation:
                raise ValueError("Conversation not found")

            if conversation.user_id != user_id:
                # Return same error to avoid information leakage
                raise ValueError("Conversation not found")

            return conversation, False

        # Create new conversation
        conversation = Conversation(user_id=user_id)
        self.session.add(conversation)
        self.session.commit()
        self.session.refresh(conversation)
        return conversation, True

    def get_conversation_history(
        self, conversation_id: uuid.UUID
    ) -> List[Message]:
        """
        Get all messages in a conversation ordered chronologically.

        Args:
            conversation_id: The conversation's unique identifier

        Returns:
            List of messages in chronological order
        """
        statement = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at)
        )
        messages = self.session.exec(statement).all()
        return list(messages)

    def save_message(
        self,
        conversation_id: uuid.UUID,
        role: str,
        content: str,
        tool_calls: Optional[Any] = None,
    ) -> Message:
        """
        Save a message to the conversation.

        Args:
            conversation_id: The conversation's unique identifier
            role: Message role ("user" or "assistant")
            content: Message text content
            tool_calls: Optional array of tool invocations (for assistant messages)

        Returns:
            The created Message
        """
        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            tool_calls=tool_calls,
        )
        self.session.add(message)

        # Update conversation's updated_at timestamp
        statement = select(Conversation).where(Conversation.id == conversation_id)
        conversation = self.session.exec(statement).first()
        if conversation:
            conversation.updated_at = datetime.utcnow()
            self.session.add(conversation)

        self.session.commit()
        self.session.refresh(message)
        return message

    def get_conversation(self, conversation_id: uuid.UUID) -> Optional[Conversation]:
        """
        Get a conversation by ID.

        Args:
            conversation_id: The conversation's unique identifier

        Returns:
            The Conversation or None if not found
        """
        statement = select(Conversation).where(Conversation.id == conversation_id)
        return self.session.exec(statement).first()
