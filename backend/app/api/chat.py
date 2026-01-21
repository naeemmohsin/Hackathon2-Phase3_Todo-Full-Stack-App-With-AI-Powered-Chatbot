"""Chat API endpoints for AI-powered todo management."""
import uuid
import logging
from typing import Optional

from fastapi import APIRouter, HTTPException, status

from app.api.deps import DbSession, CurrentUser
from app.agent.schemas import ChatRequest, ChatResponse, ToolCallInfo
from app.agent.assistant import run_agent
from app.services.chat import ChatService

# Configure logging
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.DEBUG)

router = APIRouter(tags=["chat"])


@router.get("/api/chat/health")
async def chat_health():
    """Health check endpoint for chat API."""
    return {"status": "ok", "message": "Chat API is working"}


@router.post("/api/{user_id}/chat", response_model=ChatResponse)
async def chat(
    user_id: str,
    request: ChatRequest,
    db: DbSession,
    current_user: CurrentUser,
) -> ChatResponse:
    """
    Send a chat message to the AI assistant.

    The assistant can manage tasks via MCP tools and maintains conversation
    context across multiple messages when a conversation_id is provided.

    - **user_id**: Must match the authenticated user's ID
    - **message**: Natural language message to the assistant
    - **conversation_id**: Optional ID to continue an existing conversation

    Returns the assistant's response along with any tool calls made.
    """
    logger.info(f"Chat endpoint called: user_id={user_id}, current_user.id={current_user.id}")
    logger.info(f"Request: message={request.message[:50]}..., conversation_id={request.conversation_id}")

    # Validate user_id matches authenticated user (return 404 to avoid info leakage)
    try:
        path_user_id = uuid.UUID(user_id)
    except ValueError:
        logger.error(f"Invalid user_id format: {user_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )

    if path_user_id != current_user.id:
        logger.error(f"User ID mismatch: path={path_user_id}, auth={current_user.id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )

    # Validate message is not empty
    if not request.message or not request.message.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message cannot be empty",
        )

    # Initialize chat service
    chat_service = ChatService(db)

    # Get or create conversation
    try:
        logger.info(f"Getting/creating conversation for user {current_user.id}, conversation_id={request.conversation_id}")
        conversation, is_new = chat_service.get_or_create_conversation(
            user_id=current_user.id,
            conversation_id=request.conversation_id,
        )
        logger.info(f"Conversation {'created' if is_new else 'retrieved'}: {conversation.id}")
    except ValueError as e:
        logger.error(f"Conversation lookup failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )
    except Exception as e:
        logger.error(f"Unexpected error in get_or_create_conversation: {type(e).__name__}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create conversation",
        )

    # Save user message first (before agent execution)
    chat_service.save_message(
        conversation_id=conversation.id,
        role="user",
        content=request.message.strip(),
        tool_calls=None,
    )

    # Reconstruct conversation history for agent
    history = chat_service.get_conversation_history(conversation.id)
    messages = [{"role": msg.role, "content": msg.content} for msg in history]

    # Run the agent
    try:
        logger.info(f"Running agent for user {current_user.id} with {len(messages)} messages")
        logger.debug(f"Messages: {messages}")
        response_text, tool_calls = await run_agent(
            user_id=str(current_user.id),
            messages=messages,
        )
        logger.info(f"Agent response received: {len(response_text)} chars, {len(tool_calls)} tool calls")
        logger.debug(f"Response: {response_text}")
        logger.debug(f"Tool calls: {tool_calls}")
    except Exception as e:
        # Log the actual error for debugging
        logger.error(f"Agent execution error: {type(e).__name__}: {str(e)}", exc_info=True)
        # Handle OpenAI API errors
        error_msg = str(e).lower()
        if "api" in error_msg or "openai" in error_msg or "rate" in error_msg:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="AI service temporarily unavailable. Please try again.",
            )
        # Generic error - don't expose internals
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI service temporarily unavailable. Please try again.",
        )

    # Save assistant response with tool calls
    chat_service.save_message(
        conversation_id=conversation.id,
        role="assistant",
        content=response_text,
        tool_calls=tool_calls if tool_calls else None,
    )

    # Build response
    return ChatResponse(
        conversation_id=conversation.id,
        response=response_text,
        tool_calls=[
            ToolCallInfo(
                tool=tc["tool"],
                arguments=tc.get("arguments", {}),
                result=tc.get("result"),
            )
            for tc in tool_calls
        ],
    )
