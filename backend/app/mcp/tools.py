"""MCP tool definitions for task management operations.

This module defines the MCP tools that AI agents can invoke to manage tasks.
Each tool is stateless and persists data to the PostgreSQL database.
"""

from uuid import UUID
from typing import Any

from sqlmodel import Session

from app.database import engine
from app.services import task as task_service
from app.mcp.server import mcp
from app.mcp.schemas import (
    TaskData,
    success_response,
    error_response,
    validate_uuid,
    validate_title,
    INVALID_INPUT,
    NOT_FOUND,
    SYSTEM_ERROR,
)


def get_db_session() -> Session:
    """Create a new database session for tool operations."""
    return Session(engine)


@mcp.tool()
def add_task(title: str, user_id: str) -> dict:
    """Create a new task for the authenticated user.

    This tool creates a new task in the database with the provided title.
    The task is automatically assigned to the user specified by user_id.
    The task starts with is_completed=false.

    Args:
        title: The task title (1-500 characters, required)
        user_id: UUID of the authenticated user who will own the task

    Returns:
        A structured response containing:
        - On success: {"success": true, "data": {task details}}
        - On error: {"success": false, "error": {"code": "...", "message": "..."}}

    Error codes:
        - INVALID_INPUT: Title is empty, too long, or user_id is not a valid UUID
        - SYSTEM_ERROR: Database or internal error occurred
    """
    # Validate user_id
    is_valid, error_msg = validate_uuid(user_id, "user_id")
    if not is_valid:
        return error_response(INVALID_INPUT, error_msg)

    # Validate title
    is_valid, error_msg = validate_title(title)
    if not is_valid:
        return error_response(INVALID_INPUT, error_msg)

    try:
        with get_db_session() as db:
            task = task_service.create_task(
                db=db,
                title=title.strip(),
                owner_id=UUID(user_id),
            )
            return success_response(TaskData.from_task(task).model_dump())
    except Exception as e:
        return error_response(SYSTEM_ERROR, "Failed to create task")


@mcp.tool()
def list_tasks(user_id: str) -> dict:
    """Retrieve all tasks belonging to the authenticated user.

    This tool fetches all tasks owned by the specified user from the database.
    Tasks are returned in order of creation (newest first).
    Returns an empty list if the user has no tasks.

    Args:
        user_id: UUID of the authenticated user whose tasks to retrieve

    Returns:
        A structured response containing:
        - On success: {"success": true, "data": [array of task objects]}
        - On error: {"success": false, "error": {"code": "...", "message": "..."}}

    Error codes:
        - INVALID_INPUT: user_id is not a valid UUID
        - SYSTEM_ERROR: Database or internal error occurred
    """
    # Validate user_id
    is_valid, error_msg = validate_uuid(user_id, "user_id")
    if not is_valid:
        return error_response(INVALID_INPUT, error_msg)

    try:
        with get_db_session() as db:
            tasks = task_service.list_tasks(
                db=db,
                owner_id=UUID(user_id),
            )
            task_list = [TaskData.from_task(task).model_dump() for task in tasks]
            return success_response(task_list)
    except Exception as e:
        return error_response(SYSTEM_ERROR, "Failed to retrieve tasks")


@mcp.tool()
def update_task(task_id: str, title: str, user_id: str) -> dict:
    """Update the title of an existing task owned by the user.

    This tool modifies the title of a task. It verifies ownership before
    making any changes - only the task owner can update it.

    Args:
        task_id: UUID of the task to update
        title: New task title (1-500 characters, required)
        user_id: UUID of the authenticated user (must be the task owner)

    Returns:
        A structured response containing:
        - On success: {"success": true, "data": {updated task details}}
        - On error: {"success": false, "error": {"code": "...", "message": "..."}}

    Error codes:
        - INVALID_INPUT: Title is empty/too long, or task_id/user_id is not a valid UUID
        - NOT_FOUND: Task does not exist or user is not the owner
        - SYSTEM_ERROR: Database or internal error occurred
    """
    # Validate task_id
    is_valid, error_msg = validate_uuid(task_id, "task_id")
    if not is_valid:
        return error_response(INVALID_INPUT, error_msg)

    # Validate user_id
    is_valid, error_msg = validate_uuid(user_id, "user_id")
    if not is_valid:
        return error_response(INVALID_INPUT, error_msg)

    # Validate title
    is_valid, error_msg = validate_title(title)
    if not is_valid:
        return error_response(INVALID_INPUT, error_msg)

    try:
        with get_db_session() as db:
            task = task_service.update_task(
                db=db,
                task_id=UUID(task_id),
                owner_id=UUID(user_id),
                title=title.strip(),
            )
            if task is None:
                return error_response(NOT_FOUND, "Task not found")
            return success_response(TaskData.from_task(task).model_dump())
    except Exception as e:
        return error_response(SYSTEM_ERROR, "Failed to update task")


@mcp.tool()
def complete_task(task_id: str, user_id: str) -> dict:
    """Toggle the completion status of a task owned by the user.

    This tool toggles the is_completed status of a task. If the task is
    incomplete, it becomes completed. If it's already completed, it becomes
    incomplete. Ownership is verified before making changes.

    Args:
        task_id: UUID of the task to toggle
        user_id: UUID of the authenticated user (must be the task owner)

    Returns:
        A structured response containing:
        - On success: {"success": true, "data": {task with new completion status}}
        - On error: {"success": false, "error": {"code": "...", "message": "..."}}

    Error codes:
        - INVALID_INPUT: task_id or user_id is not a valid UUID
        - NOT_FOUND: Task does not exist or user is not the owner
        - SYSTEM_ERROR: Database or internal error occurred
    """
    # Validate task_id
    is_valid, error_msg = validate_uuid(task_id, "task_id")
    if not is_valid:
        return error_response(INVALID_INPUT, error_msg)

    # Validate user_id
    is_valid, error_msg = validate_uuid(user_id, "user_id")
    if not is_valid:
        return error_response(INVALID_INPUT, error_msg)

    try:
        with get_db_session() as db:
            task = task_service.toggle_task(
                db=db,
                task_id=UUID(task_id),
                owner_id=UUID(user_id),
            )
            if task is None:
                return error_response(NOT_FOUND, "Task not found")
            return success_response(TaskData.from_task(task).model_dump())
    except Exception as e:
        return error_response(SYSTEM_ERROR, "Failed to complete task")


@mcp.tool()
def delete_task(task_id: str, user_id: str) -> dict:
    """Permanently delete a task owned by the user.

    This tool removes a task from the database. It verifies ownership before
    deleting - only the task owner can delete it. This action is irreversible.

    Args:
        task_id: UUID of the task to delete
        user_id: UUID of the authenticated user (must be the task owner)

    Returns:
        A structured response containing:
        - On success: {"success": true, "data": {"deleted": true, "task_id": "..."}}
        - On error: {"success": false, "error": {"code": "...", "message": "..."}}

    Error codes:
        - INVALID_INPUT: task_id or user_id is not a valid UUID
        - NOT_FOUND: Task does not exist or user is not the owner
        - SYSTEM_ERROR: Database or internal error occurred
    """
    # Validate task_id
    is_valid, error_msg = validate_uuid(task_id, "task_id")
    if not is_valid:
        return error_response(INVALID_INPUT, error_msg)

    # Validate user_id
    is_valid, error_msg = validate_uuid(user_id, "user_id")
    if not is_valid:
        return error_response(INVALID_INPUT, error_msg)

    try:
        with get_db_session() as db:
            deleted = task_service.delete_task(
                db=db,
                task_id=UUID(task_id),
                owner_id=UUID(user_id),
            )
            if not deleted:
                return error_response(NOT_FOUND, "Task not found")
            return success_response({"deleted": True, "task_id": task_id})
    except Exception as e:
        return error_response(SYSTEM_ERROR, "Failed to delete task")
