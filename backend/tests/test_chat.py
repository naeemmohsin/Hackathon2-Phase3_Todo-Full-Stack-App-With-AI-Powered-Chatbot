"""Tests for the chat API endpoints."""
import uuid
from unittest.mock import patch, AsyncMock

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine, select
from sqlmodel.pool import StaticPool

from app.main import app
from app.api.deps import get_db
from app.models.user import User
from app.models.conversation import Conversation
from app.models.message import Message
from app.services.auth import hash_password, create_access_token


# Test fixtures
@pytest.fixture(name="engine")
def engine_fixture():
    """Create in-memory SQLite engine for testing."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    return engine


@pytest.fixture(name="session")
def session_fixture(engine):
    """Create database session for testing."""
    with Session(engine) as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(session):
    """Create test client with overridden dependencies."""
    def get_session_override():
        yield session

    app.dependency_overrides[get_session] = get_session_override
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()


@pytest.fixture(name="test_user")
def test_user_fixture(session):
    """Create a test user."""
    user = User(
        id=uuid.uuid4(),
        email="testuser@example.com",
        password_hash=hash_password("password123"),
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture(name="auth_headers")
def auth_headers_fixture(test_user):
    """Create authentication headers for test user."""
    token = create_access_token(user_id=test_user.id, email=test_user.email)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(name="test_conversation")
def test_conversation_fixture(session, test_user):
    """Create a test conversation."""
    conversation = Conversation(
        id=uuid.uuid4(),
        user_id=test_user.id,
    )
    session.add(conversation)
    session.commit()
    session.refresh(conversation)
    return conversation


# Test: Send message without conversation_id creates new conversation (T053)
def test_send_message_creates_new_conversation(client, test_user, auth_headers, session):
    """Test that sending a message without conversation_id creates a new conversation."""
    with patch("app.api.chat.run_agent", new_callable=AsyncMock) as mock_run_agent:
        mock_run_agent.return_value = ("Here are your tasks.", [])

        response = client.post(
            f"/api/{test_user.id}/chat",
            json={"message": "What tasks do I have?"},
            headers=auth_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert "conversation_id" in data
        assert data["response"] == "Here are your tasks."
        assert data["tool_calls"] == []

        # Verify conversation was created in database
        conv_id = uuid.UUID(data["conversation_id"])
        conversation = session.exec(
            select(Conversation).where(Conversation.id == conv_id)
        ).first()
        assert conversation is not None
        assert conversation.user_id == test_user.id


# Test: Continue conversation with existing conversation_id has context (T054)
def test_continue_conversation_with_existing_id(
    client, test_user, auth_headers, session, test_conversation
):
    """Test that continuing a conversation with existing ID works."""
    # Add a previous message to the conversation
    prev_message = Message(
        conversation_id=test_conversation.id,
        role="user",
        content="Add task: Review PR",
    )
    session.add(prev_message)
    session.commit()

    with patch("app.api.chat.run_agent", new_callable=AsyncMock) as mock_run_agent:
        mock_run_agent.return_value = ("I've marked the task as complete.", [])

        response = client.post(
            f"/api/{test_user.id}/chat",
            json={
                "message": "Mark it as done",
                "conversation_id": str(test_conversation.id),
            },
            headers=auth_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert data["conversation_id"] == str(test_conversation.id)

        # Verify run_agent was called with history
        call_args = mock_run_agent.call_args
        messages = call_args.kwargs.get("messages") or call_args.args[1]
        assert len(messages) >= 2  # Previous message + new message


# Test: Agent invokes correct MCP tools for task operations (T055)
def test_agent_invokes_mcp_tools(client, test_user, auth_headers):
    """Test that agent tool calls are included in response."""
    tool_calls = [
        {
            "tool": "list_tasks",
            "arguments": {"user_id": str(test_user.id)},
            "result": {"success": True, "data": []},
        }
    ]

    with patch("app.api.chat.run_agent", new_callable=AsyncMock) as mock_run_agent:
        mock_run_agent.return_value = ("You have no tasks yet.", tool_calls)

        response = client.post(
            f"/api/{test_user.id}/chat",
            json={"message": "Show my tasks"},
            headers=auth_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data["tool_calls"]) == 1
        assert data["tool_calls"][0]["tool"] == "list_tasks"


# Test: Invalid conversation_id returns 404 (T056)
def test_invalid_conversation_id_returns_404(client, test_user, auth_headers):
    """Test that invalid conversation_id returns 404."""
    fake_conv_id = str(uuid.uuid4())

    with patch("app.api.chat.run_agent", new_callable=AsyncMock) as mock_run_agent:
        response = client.post(
            f"/api/{test_user.id}/chat",
            json={
                "message": "Hello",
                "conversation_id": fake_conv_id,
            },
            headers=auth_headers,
        )

        assert response.status_code == 404
        assert response.json()["detail"] == "Conversation not found"


# Test: Unauthenticated request returns 401 (T057)
def test_unauthenticated_request_returns_401(client, test_user):
    """Test that unauthenticated request returns 401."""
    response = client.post(
        f"/api/{test_user.id}/chat",
        json={"message": "Hello"},
    )

    assert response.status_code == 403  # HTTPBearer returns 403 when no token


# Test: Empty message returns 400 (T058)
def test_empty_message_returns_400(client, test_user, auth_headers):
    """Test that empty message returns 400."""
    response = client.post(
        f"/api/{test_user.id}/chat",
        json={"message": ""},
        headers=auth_headers,
    )

    assert response.status_code == 422  # Pydantic validation error for min_length


def test_whitespace_only_message_returns_400(client, test_user, auth_headers):
    """Test that whitespace-only message returns 400."""
    with patch("app.api.chat.run_agent", new_callable=AsyncMock):
        response = client.post(
            f"/api/{test_user.id}/chat",
            json={"message": "   "},
            headers=auth_headers,
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "Message cannot be empty"


# Test: User ID mismatch returns 404 (security - no info leakage)
def test_user_id_mismatch_returns_404(client, test_user, auth_headers):
    """Test that mismatched user_id returns 404 (not 403 for security)."""
    other_user_id = str(uuid.uuid4())

    response = client.post(
        f"/api/{other_user_id}/chat",
        json={"message": "Hello"},
        headers=auth_headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Conversation not found"


# Test: Conversation belonging to different user returns 404
def test_other_users_conversation_returns_404(
    client, test_user, auth_headers, session
):
    """Test that accessing another user's conversation returns 404."""
    # Create another user's conversation
    other_user = User(
        id=uuid.uuid4(),
        email="other@example.com",
        password_hash=hash_password("password123"),
    )
    session.add(other_user)
    session.commit()

    other_conversation = Conversation(
        id=uuid.uuid4(),
        user_id=other_user.id,
    )
    session.add(other_conversation)
    session.commit()

    with patch("app.api.chat.run_agent", new_callable=AsyncMock):
        response = client.post(
            f"/api/{test_user.id}/chat",
            json={
                "message": "Hello",
                "conversation_id": str(other_conversation.id),
            },
            headers=auth_headers,
        )

        assert response.status_code == 404
        assert response.json()["detail"] == "Conversation not found"
