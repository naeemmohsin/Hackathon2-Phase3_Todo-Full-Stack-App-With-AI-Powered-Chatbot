"""Pydantic schemas for chat API request/response models."""
import uuid
from typing import Optional, List, Any

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Request schema for chat endpoint."""

    message: str = Field(
        ...,
        min_length=1,
        max_length=4000,
        description="User's natural language message",
    )
    conversation_id: Optional[uuid.UUID] = Field(
        default=None,
        description="Optional conversation ID to continue existing chat",
    )


class ToolCallInfo(BaseModel):
    """Information about a tool call made by the agent."""

    tool: str = Field(..., description="Name of the MCP tool invoked")
    arguments: dict = Field(
        default_factory=dict, description="Arguments passed to the tool"
    )
    result: Any = Field(default=None, description="Result returned by the tool")


class ChatResponse(BaseModel):
    """Response schema for chat endpoint."""

    conversation_id: uuid.UUID = Field(
        ..., description="Conversation ID (new or existing)"
    )
    response: str = Field(..., description="AI assistant's natural language response")
    tool_calls: List[ToolCallInfo] = Field(
        default_factory=list, description="List of MCP tools invoked during this request"
    )
