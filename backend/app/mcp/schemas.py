"""Response schemas and helper functions for MCP tools."""

from datetime import datetime
from typing import Any, Optional, List
from uuid import UUID
from pydantic import BaseModel


# Error code constants
INVALID_INPUT = "INVALID_INPUT"
NOT_FOUND = "NOT_FOUND"
SYSTEM_ERROR = "SYSTEM_ERROR"


class ErrorDetail(BaseModel):
    """Error details for failed tool operations."""

    code: str
    message: str


class TaskData(BaseModel):
    """Serialized task data for tool responses."""

    id: str
    title: str
    is_completed: bool
    owner_id: str
    created_at: str
    updated_at: str

    @classmethod
    def from_task(cls, task: Any) -> "TaskData":
        """Create TaskData from a Task model instance."""
        return cls(
            id=str(task.id),
            title=task.title,
            is_completed=task.is_completed,
            owner_id=str(task.owner_id),
            created_at=task.created_at.isoformat() + "Z",
            updated_at=task.updated_at.isoformat() + "Z",
        )


class ToolResponse(BaseModel):
    """Standard response wrapper for all MCP tool outputs."""

    success: bool
    data: Optional[Any] = None
    error: Optional[ErrorDetail] = None


def success_response(data: Any) -> dict:
    """Create a successful tool response.

    Args:
        data: The data payload to return

    Returns:
        Dictionary with success=True and data payload
    """
    return {"success": True, "data": data}


def error_response(code: str, message: str) -> dict:
    """Create an error tool response.

    Args:
        code: Machine-readable error code (INVALID_INPUT, NOT_FOUND, SYSTEM_ERROR)
        message: Human-readable error message

    Returns:
        Dictionary with success=False and error details
    """
    return {"success": False, "error": {"code": code, "message": message}}


def validate_uuid(value: str, field_name: str = "id") -> tuple[bool, Optional[str]]:
    """Validate that a string is a valid UUID format.

    Args:
        value: String to validate
        field_name: Name of the field for error messages

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not value or not value.strip():
        return False, f"{field_name} is required"

    try:
        UUID(value.strip())
        return True, None
    except (ValueError, AttributeError):
        return False, f"{field_name} must be a valid UUID"


def validate_title(title: str) -> tuple[bool, Optional[str]]:
    """Validate task title meets requirements (1-500 characters).

    Args:
        title: Task title to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not title:
        return False, "Title is required"

    stripped = title.strip()
    if not stripped:
        return False, "Title cannot be empty"

    if len(stripped) > 500:
        return False, "Title must be 1-500 characters"

    return True, None
