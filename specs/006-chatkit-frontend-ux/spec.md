# Feature Specification: ChatKit Frontend & Conversational UX

**Feature Branch**: `006-chatkit-frontend-ux`
**Created**: 2026-01-20
**Status**: Draft
**Input**: User description: "Build a chat-based UI for managing todos via natural language, integrating with the stateless chat API from Spec-5"

## Overview

This specification defines the frontend chat interface for Phase-3's conversational todo management. Users interact with an AI assistant through a chat UI to manage their todos using natural language. The frontend integrates with the stateless chat API (Spec-5) via authenticated REST calls.

## Target Audience

- **Hackathon evaluators**: Assessing AI chat UX quality and frontend-AI integration
- **Developers**: Reviewing frontend implementation patterns and API integration

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Send Chat Message (Priority: P1)

An authenticated user opens the chat interface and sends a natural language message to manage their todos. The message is sent to the backend API, and the assistant's response is displayed in the chat.

**Why this priority**: This is the core interaction. Without the ability to send messages and see responses, the chat feature has no value.

**Independent Test**: Type "What tasks do I have?" in the chat input, submit, and verify the assistant response appears in the message list.

**Acceptance Scenarios**:

1. **Given** an authenticated user on the chat page, **When** they type a message and press send, **Then** the message appears in the chat as a user message, and the assistant's response appears below it.

2. **Given** an authenticated user on the chat page, **When** they type a message and press Enter, **Then** the message is submitted (keyboard shortcut works).

3. **Given** the user submits a message, **When** waiting for response, **Then** a loading indicator is shown until the response arrives.

---

### User Story 2 - View Conversation History (Priority: P1)

An authenticated user returns to the chat page and sees their previous conversation messages. Messages are loaded from the persisted conversation state.

**Why this priority**: Conversation continuity is essential for natural multi-turn interactions and context awareness.

**Independent Test**: Send a message, navigate away, return to chat, and verify previous messages are displayed.

**Acceptance Scenarios**:

1. **Given** a user with an existing conversation, **When** they open the chat page, **Then** previous messages are displayed in chronological order.

2. **Given** a user with no previous conversation, **When** they open the chat page, **Then** an empty state message is shown (e.g., "Start a conversation to manage your tasks").

3. **Given** a user sends a new message in an existing conversation, **When** the response arrives, **Then** the new messages appear appended to the history.

---

### User Story 3 - Message Display & Differentiation (Priority: P1)

User messages and assistant messages are visually distinct in the chat interface. Users can easily identify who sent each message.

**Why this priority**: Clear visual differentiation is fundamental to chat UX and prevents confusion about conversation flow.

**Independent Test**: Send a message and verify user message appears on the right (or styled differently) while assistant response appears on the left (or with distinct styling).

**Acceptance Scenarios**:

1. **Given** a chat with user and assistant messages, **When** viewing the conversation, **Then** user messages are visually distinct from assistant messages (alignment, color, or styling).

2. **Given** an assistant message that includes task operation results, **When** displayed, **Then** the response is rendered as readable text (not raw JSON).

---

### User Story 4 - Error State Handling (Priority: P2)

When API errors occur, the user sees a friendly error message instead of the application crashing or showing technical details.

**Why this priority**: Graceful error handling ensures usability when things go wrong, but the happy path must work first.

**Independent Test**: Simulate a network error (disconnect) and verify an error message appears in the chat or as a notification.

**Acceptance Scenarios**:

1. **Given** the API returns an error, **When** displaying the result, **Then** a user-friendly error message is shown (not a stack trace or raw error).

2. **Given** the network is unavailable, **When** sending a message, **Then** the user is informed the message could not be sent.

3. **Given** the user's session expires (401), **When** sending a message, **Then** the user is redirected to the login page.

---

### User Story 5 - Loading States (Priority: P2)

The UI provides visual feedback during loading operations so users know the system is working.

**Why this priority**: Loading states prevent user confusion and repeated submissions, improving perceived performance.

**Independent Test**: Send a message and observe that a loading spinner or typing indicator appears while waiting for the response.

**Acceptance Scenarios**:

1. **Given** a message is sent, **When** awaiting response, **Then** a loading indicator is visible (spinner, typing indicator, or similar).

2. **Given** the chat is loading initial conversation history, **When** the page loads, **Then** a loading state is shown until history is fetched.

3. **Given** a message is being sent, **When** the send button is pressed, **Then** the input is disabled to prevent duplicate submissions.

---

### User Story 6 - Start New Conversation (Priority: P3)

Users can start a fresh conversation, clearing the context from previous interactions.

**Why this priority**: Useful for resetting context, but most users will work within a single continuous conversation.

**Independent Test**: Click "New Conversation" button and verify the chat clears and a new conversation_id is used for subsequent messages.

**Acceptance Scenarios**:

1. **Given** a user with an existing conversation, **When** they click "New Conversation", **Then** the chat is cleared and subsequent messages use a new conversation_id.

2. **Given** a new conversation is started, **When** viewing the chat, **Then** the empty state message is shown.

---

### Edge Cases

- What happens when the user submits an empty message? → Submit button is disabled; empty messages are not sent.
- What happens when the assistant takes longer than expected? → Loading state persists; timeout after 30 seconds shows error message.
- What happens when the user rapidly sends multiple messages? → Messages queue and are sent sequentially to maintain order.
- What happens when the page is refreshed during a pending request? → Pending message is lost; user can resend.
- What happens when conversation_id becomes invalid (deleted)? → Start a new conversation automatically.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST display a chat interface accessible from the authenticated user's dashboard
- **FR-002**: System MUST allow users to type and submit messages via text input
- **FR-003**: System MUST send messages to POST /api/{user_id}/chat with valid JWT authentication
- **FR-004**: System MUST display user messages and assistant responses in a scrollable message list
- **FR-005**: System MUST visually differentiate user messages from assistant messages
- **FR-006**: System MUST persist and restore conversation_id across page reloads (localStorage)
- **FR-007**: System MUST display loading state while awaiting API response
- **FR-008**: System MUST display user-friendly error messages on API errors
- **FR-009**: System MUST redirect to login page when receiving 401 Unauthorized response
- **FR-010**: System MUST disable message input while a request is pending
- **FR-011**: System MUST auto-scroll to the latest message when new messages arrive
- **FR-012**: System MUST allow users to start a new conversation (clear conversation_id)

### Non-Functional Requirements

- **NFR-001**: Chat UI MUST be responsive and functional on mobile viewport widths (320px+)
- **NFR-002**: Message submission MUST feel responsive (optimistic UI updates for user messages)
- **NFR-003**: UI MUST remain functional when JavaScript executes slowly (no layout jank)
- **NFR-004**: Chat history MUST be reconstructed from API response, not stored locally (stateless frontend)

### Key Entities

- **Message**: Represents a chat message with role (user/assistant), content (text), timestamp, and optional tool_calls display
- **Conversation**: Represents a chat session identified by conversation_id, persisted in localStorage for continuity

## Integration Points

### API Contract (from Spec-5)

**Endpoint**: POST /api/{user_id}/chat

**Request**:
```json
{
  "message": "User's natural language message",
  "conversation_id": "optional-uuid-for-continuation"
}
```

**Response** (200 OK):
```json
{
  "conversation_id": "uuid",
  "response": "Assistant's natural language response",
  "tool_calls": [
    {
      "tool": "add_task",
      "arguments": {"title": "buy groceries"},
      "result": {"success": true, "data": {...}}
    }
  ]
}
```

**Error Responses**:
- 400 Bad Request: Empty or invalid message
- 401 Unauthorized: Invalid/expired JWT
- 404 Not Found: Invalid conversation_id
- 503 Service Unavailable: AI service unavailable

### Authentication

- JWT token retrieved from localStorage (existing auth pattern from Phase-2)
- All API calls include Authorization: Bearer {token} header
- 401 responses trigger redirect to /login and token clear

## Constraints

- **Framework**: OpenAI ChatKit for chat UI components (as specified by user)
- **Communication**: REST API only (no WebSockets, no streaming)
- **Auth**: Better Auth integration from Phase-2 (JWT in localStorage)
- **Business Logic**: No frontend task manipulation - all operations via chat API
- **State**: Frontend must remain stateless across reloads (only conversation_id in localStorage)

## Out of Scope

The following are explicitly NOT part of this specification:

- **Voice input/output**: Text-only interface
- **Streaming responses**: Full response displayed on completion only
- **UI theming system**: Use existing application styles
- **Search/filter in chat history**: Simple chronological display
- **Message editing/deletion**: Append-only message display
- **Multiple conversations**: Single active conversation per user
- **Offline support**: Requires network connectivity
- **File attachments**: Text messages only

## Assumptions

1. OpenAI ChatKit is compatible with Next.js 14 and can be integrated via npm
2. The chat API (Spec-5) is implemented and available at the expected endpoint
3. Users access the chat from an authenticated session (existing dashboard patterns apply)
4. The existing Better Auth + JWT pattern remains the authentication mechanism
5. Chat is accessed from a dedicated page/route, not embedded in dashboard

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can manage todos through chat (create, list, update, complete, delete) by sending natural language messages
- **SC-002**: Chat interface clearly shows which messages are from the user and which are from the assistant
- **SC-003**: Conversations persist correctly - returning users see their previous messages
- **SC-004**: All chat API requests include valid JWT authentication
- **SC-005**: Loading, empty, and error states are handled with appropriate visual feedback
- **SC-006**: Chat works on both desktop and mobile screen sizes
