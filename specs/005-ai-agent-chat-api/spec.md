# Feature Specification: AI Agent & Stateless Chat API

**Feature Branch**: `005-ai-agent-chat-api`
**Created**: 2026-01-20
**Status**: Draft
**Input**: User description: "Enable natural-language todo management using OpenAI Agents SDK. Orchestrate MCP tool usage via a stateless chat API."

## Overview

This specification defines the AI Agent and Chat API layer for Phase-3. The agent enables users to manage their todos through natural language conversation. All conversation history is persisted to the database and reconstructed per request, ensuring the backend remains stateless.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Send Chat Message (Priority: P1)

An authenticated user sends a natural language message to the chat API. The agent processes the message, determines the appropriate action, invokes MCP tools if needed, and returns a response. This is the core interaction that enables conversational todo management.

**Why this priority**: This is the fundamental interaction without which the chat feature has no value. Users must be able to send messages and receive responses.

**Independent Test**: Send a POST request to `/api/{user_id}/chat` with a message like "What tasks do I have?" and verify the agent responds with the task list obtained via the `list_tasks` MCP tool.

**Acceptance Scenarios**:

1. **Given** an authenticated user with valid JWT, **When** they send a chat message "What tasks do I have?", **Then** the agent invokes `list_tasks` MCP tool and returns a natural language response listing their tasks.

2. **Given** an authenticated user with valid JWT, **When** they send a chat message "Add a task to buy groceries", **Then** the agent invokes `add_task` MCP tool with title "buy groceries" and returns confirmation of the created task.

3. **Given** an unauthenticated request, **When** a chat message is sent, **Then** the API returns HTTP 401 Unauthorized.

---

### User Story 2 - Continue Conversation (Priority: P1)

An authenticated user continues an existing conversation by providing a `conversation_id`. The system reconstructs the conversation history from the database and provides it to the agent for context-aware responses.

**Why this priority**: Continuity is essential for natural conversation. Without history reconstruction, each message would be isolated and users couldn't have multi-turn interactions.

**Independent Test**: Start a conversation asking "Add task: Review PR", then in a follow-up message with the same conversation_id say "Mark it as done" - the agent should understand "it" refers to the previously created task.

**Acceptance Scenarios**:

1. **Given** a user with an existing conversation, **When** they send a follow-up message with the same `conversation_id`, **Then** the agent has access to prior messages and responds with appropriate context.

2. **Given** a user sends a message without `conversation_id`, **When** processing the request, **Then** a new conversation is created and its ID is returned in the response.

3. **Given** a user provides an invalid `conversation_id`, **When** processing the request, **Then** the API returns HTTP 404 Not Found.

---

### User Story 3 - Agent Tool Selection (Priority: P2)

The AI agent correctly interprets user intent and selects the appropriate MCP tool. The agent must handle various phrasings of the same intent (e.g., "finish task", "complete task", "mark as done" all map to `complete_task`).

**Why this priority**: Accurate intent recognition is crucial for usability, but the system can provide value even with basic exact-match understanding.

**Independent Test**: Send messages with various phrasings for task completion and verify the agent consistently invokes the `complete_task` MCP tool.

**Acceptance Scenarios**:

1. **Given** a user says "Create a task called write docs", **When** the agent processes this, **Then** it invokes `add_task` with title "write docs".

2. **Given** a user says "Show me my todos", **When** the agent processes this, **Then** it invokes `list_tasks` to retrieve tasks.

3. **Given** a user says "Mark 'buy groceries' as complete", **When** the agent processes this, **Then** it invokes `complete_task` with the appropriate task_id.

4. **Given** a user says "Delete the task about meetings", **When** the agent processes this, **Then** it invokes `delete_task` with the appropriate task_id.

5. **Given** a user says "Change 'buy groceries' to 'buy organic groceries'", **When** the agent processes this, **Then** it invokes `update_task` with the new title.

---

### User Story 4 - Error Handling (Priority: P2)

The agent gracefully handles errors from MCP tools and communicates failures to the user in natural language. Errors should not expose internal system details.

**Why this priority**: Robust error handling ensures users understand when operations fail without exposing security-sensitive information.

**Independent Test**: Ask the agent to complete a task that doesn't exist and verify it returns a user-friendly error message rather than a stack trace.

**Acceptance Scenarios**:

1. **Given** the agent invokes an MCP tool that returns NOT_FOUND error, **When** responding to user, **Then** it explains the task was not found in natural language.

2. **Given** the agent invokes an MCP tool that returns INVALID_INPUT error, **When** responding to user, **Then** it explains what input was invalid.

3. **Given** a system error occurs, **When** responding to user, **Then** it provides a generic error message without exposing internals.

---

### User Story 5 - Conversation History Persistence (Priority: P2)

All messages (user and assistant) are persisted to the database. The conversation can be reconstructed at any time from stored records. This ensures stateless backend operation.

**Why this priority**: Persistence is required by the constitution's stateless design principle, but the chat can function for single-turn interactions even without persistence.

**Independent Test**: Send a message, restart the server, send a follow-up with the same conversation_id, and verify the agent has context from before the restart.

**Acceptance Scenarios**:

1. **Given** a user sends a message, **When** the request completes, **Then** both the user message and assistant response are stored in the database.

2. **Given** the server restarts, **When** a user continues a conversation, **Then** all prior history is available to the agent.

3. **Given** a conversation exists, **When** reconstructing history, **Then** messages are returned in chronological order.

---

### Edge Cases

- What happens when a user references a task that doesn't exist? → Agent should gracefully inform the user.
- What happens when the conversation_id belongs to a different user? → Return 404 (not 403) to avoid information leakage.
- What happens when the message is empty? → Return 400 Bad Request with validation error.
- What happens when the OpenAI API is unavailable? → Return 503 Service Unavailable with retry guidance.
- What happens when a user asks about tasks but has none? → Agent should respond naturally ("You don't have any tasks yet").

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST expose a POST endpoint at `/api/{user_id}/chat` for chat interactions
- **FR-002**: System MUST require valid JWT authentication for all chat endpoints
- **FR-003**: System MUST validate that the authenticated user matches the `user_id` path parameter
- **FR-004**: System MUST persist all messages (user and assistant) to the database
- **FR-005**: System MUST reconstruct conversation history from database for each request
- **FR-006**: System MUST use OpenAI Agents SDK for agent orchestration
- **FR-007**: Agent MUST have access to all 5 MCP tools: add_task, list_tasks, update_task, complete_task, delete_task
- **FR-008**: System MUST return conversation_id in all responses
- **FR-009**: System MUST return tool_calls array showing which MCP tools were invoked
- **FR-010**: System MUST create new conversation when conversation_id is not provided
- **FR-011**: System MUST return 404 when conversation_id doesn't exist or belongs to different user

### Non-Functional Requirements

- **NFR-001**: Chat response latency SHOULD be under 5 seconds for typical queries
- **NFR-002**: System MUST be stateless - no in-memory conversation state
- **NFR-003**: System MUST handle concurrent requests from the same user
- **NFR-004**: Error messages MUST NOT expose database schema or internal implementation details

### Key Entities

- **Conversation**: Represents a chat session with id, user_id (owner), created_at, updated_at
- **Message**: Represents a single message with id, conversation_id, role (user/assistant), content, tool_calls (JSON), created_at

## API Contract

### POST /api/{user_id}/chat

**Request**:
```json
{
  "message": "Add a task to buy groceries",
  "conversation_id": "optional-uuid"
}
```

**Response** (200 OK):
```json
{
  "conversation_id": "uuid",
  "response": "I've added 'buy groceries' to your task list.",
  "tool_calls": [
    {
      "tool": "add_task",
      "arguments": {"title": "buy groceries", "user_id": "user-uuid"},
      "result": {"success": true, "data": {...}}
    }
  ]
}
```

**Error Responses**:
- 400 Bad Request: Invalid input (empty message, malformed JSON)
- 401 Unauthorized: Missing or invalid JWT token
- 404 Not Found: Invalid conversation_id
- 503 Service Unavailable: OpenAI API unavailable

## Out of Scope

The following are explicitly NOT part of this specification:

- **Frontend chat UI**: Covered in Spec-6
- **Streaming responses**: Future enhancement
- **Multi-agent workflows**: Single agent only
- **Voice input/output**: Text only
- **File attachments**: Text messages only
- **Message editing/deletion**: Append-only history

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can send natural language messages and receive relevant responses
- **SC-002**: Agent correctly invokes MCP tools for at least 90% of clear task-related requests
- **SC-003**: Conversation history survives server restarts (stateless verification)
- **SC-004**: All chat interactions require valid JWT authentication (security verification)
- **SC-005**: Response includes conversation_id and tool_calls for transparency
