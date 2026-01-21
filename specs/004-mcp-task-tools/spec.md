# Feature Specification: MCP Server & Task Tooling

**Feature Branch**: `004-mcp-task-tools`
**Created**: 2026-01-20
**Status**: Draft
**Input**: Spec-4: MCP Server & Task Tooling for AI Chatbot Extension (Phase-3)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - AI Agent Creates Task (Priority: P1)

An AI agent receives a natural language request from a user to create a new task. The agent invokes the `add_task` MCP tool with the task title and authenticated user context. The tool creates the task in the database and returns a structured confirmation with the new task details.

**Why this priority**: Task creation is the foundational operation. Without it, no other task management scenarios can be tested or demonstrated. This proves the core MCP tool architecture works end-to-end.

**Independent Test**: Can be fully tested by invoking the `add_task` tool with valid parameters and verifying the task appears in the database with correct ownership.

**Acceptance Scenarios**:

1. **Given** a valid user context with user_id, **When** `add_task` is called with title "Buy groceries", **Then** a new task is created with the provided title, is_completed=false, owner_id matching the user, and a unique task ID is returned
2. **Given** a valid user context, **When** `add_task` is called with an empty title, **Then** the tool returns a structured error indicating invalid input
3. **Given** no user context (unauthenticated), **When** `add_task` is called, **Then** the tool returns an authentication error

---

### User Story 2 - AI Agent Lists User Tasks (Priority: P1)

An AI agent needs to show the user their current tasks. The agent invokes the `list_tasks` MCP tool with the authenticated user context. The tool retrieves all tasks belonging to that user from the database and returns them as a structured list.

**Why this priority**: Listing tasks is essential for any conversational interaction. Users need to see their tasks before they can update, complete, or delete them. This validates user isolation works correctly.

**Independent Test**: Can be fully tested by creating several tasks for a user, then invoking `list_tasks` and verifying only that user's tasks are returned.

**Acceptance Scenarios**:

1. **Given** a user with 3 existing tasks, **When** `list_tasks` is called with that user's context, **Then** exactly those 3 tasks are returned with all their details
2. **Given** a user with no tasks, **When** `list_tasks` is called, **Then** an empty list is returned (not an error)
3. **Given** User A has tasks and User B has different tasks, **When** `list_tasks` is called for User A, **Then** only User A's tasks are returned (User B's tasks are never visible)

---

### User Story 3 - AI Agent Updates Task Title (Priority: P2)

An AI agent receives a request to modify an existing task's title. The agent invokes the `update_task` MCP tool with the task ID, new title, and user context. The tool verifies ownership, updates the task in the database, and returns the updated task details.

**Why this priority**: Updating tasks is a common operation but depends on the ability to list and identify tasks first. It validates that ownership checks work for mutations.

**Independent Test**: Can be fully tested by creating a task, then invoking `update_task` with a new title and verifying the change persists.

**Acceptance Scenarios**:

1. **Given** a user owns a task with ID X and title "Old title", **When** `update_task` is called with task_id=X and title="New title", **Then** the task's title is updated and the updated task is returned
2. **Given** User A tries to update User B's task, **When** `update_task` is called, **Then** an authorization error is returned and the task remains unchanged
3. **Given** a non-existent task ID, **When** `update_task` is called, **Then** a "task not found" error is returned

---

### User Story 4 - AI Agent Completes Task (Priority: P2)

An AI agent receives a request to mark a task as completed. The agent invokes the `complete_task` MCP tool with the task ID and user context. The tool verifies ownership, toggles the completion status, and returns the updated task.

**Why this priority**: Task completion is the primary value action in a todo app. It validates the toggle operation works correctly with ownership checks.

**Independent Test**: Can be fully tested by creating an incomplete task, invoking `complete_task`, and verifying is_completed changes to true.

**Acceptance Scenarios**:

1. **Given** a user owns an incomplete task, **When** `complete_task` is called, **Then** the task's is_completed becomes true and the updated task is returned
2. **Given** a user owns a completed task, **When** `complete_task` is called, **Then** the task's is_completed toggles to false (undo completion)
3. **Given** User A tries to complete User B's task, **When** `complete_task` is called, **Then** an authorization error is returned

---

### User Story 5 - AI Agent Deletes Task (Priority: P3)

An AI agent receives a request to delete a task. The agent invokes the `delete_task` MCP tool with the task ID and user context. The tool verifies ownership, removes the task from the database, and returns a confirmation.

**Why this priority**: Deletion is a destructive operation and less frequently needed than other operations. It completes the CRUD cycle but is lower priority than create/read/update.

**Independent Test**: Can be fully tested by creating a task, invoking `delete_task`, and verifying the task no longer exists.

**Acceptance Scenarios**:

1. **Given** a user owns a task, **When** `delete_task` is called with that task's ID, **Then** the task is permanently removed and a success confirmation is returned
2. **Given** User A tries to delete User B's task, **When** `delete_task` is called, **Then** an authorization error is returned and the task remains
3. **Given** a non-existent task ID, **When** `delete_task` is called, **Then** a "task not found" error is returned

---

### Edge Cases

- What happens when a tool is called with malformed input (invalid UUID format, missing required fields)?
  - The tool MUST return a structured error with a clear message, not crash or return unstructured output
- What happens when the database is temporarily unavailable?
  - The tool MUST return a structured error indicating a system issue, not expose internal details
- What happens when a task title exceeds the maximum length (500 characters)?
  - The tool MUST validate input and return a structured error before attempting database operation
- What happens when concurrent requests modify the same task?
  - The tool MUST use database transactions to ensure consistency; last write wins but no data corruption

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST expose an MCP server that implements the Model Context Protocol specification
- **FR-002**: System MUST provide five MCP tools: `add_task`, `list_tasks`, `update_task`, `complete_task`, `delete_task`
- **FR-003**: Each tool MUST accept a user_id parameter derived from JWT authentication context
- **FR-004**: Each tool MUST validate that the user_id has permission to perform the requested operation
- **FR-005**: The `add_task` tool MUST create a new task with: title (required, 1-500 chars), is_completed=false, owner_id=user_id, auto-generated UUID, timestamps
- **FR-006**: The `list_tasks` tool MUST return all tasks where owner_id matches the authenticated user_id
- **FR-007**: The `update_task` tool MUST modify only the title field of an existing task owned by the user
- **FR-008**: The `complete_task` tool MUST toggle the is_completed field of an existing task owned by the user
- **FR-009**: The `delete_task` tool MUST permanently remove an existing task owned by the user
- **FR-010**: All tools MUST return structured responses with consistent schema (success with data, or error with message and code)
- **FR-011**: All tools MUST be stateless - no in-memory caching, session state, or request correlation
- **FR-012**: All data persistence MUST use the existing Phase-2 PostgreSQL database and Task schema
- **FR-013**: All tools MUST return deterministic responses for identical inputs and database state
- **FR-014**: Tools MUST NOT expose database implementation details in error messages

### Non-Functional Requirements

- **NFR-001**: Tool responses MUST complete within 2 seconds under normal database load
- **NFR-002**: Tools MUST handle database connection failures gracefully with structured error responses
- **NFR-003**: Tools MUST validate all input parameters before database operations

### Key Entities

- **Task**: Represents a todo item. Attributes: id (UUID), title (string, 1-500 chars), is_completed (boolean), owner_id (UUID, references User), created_at (timestamp), updated_at (timestamp). Reuses existing Phase-2 schema.
- **User Context**: Represents the authenticated user making the request. Contains user_id (UUID) derived from validated JWT token. Not stored by MCP tools - passed per request.
- **Tool Response**: Structured output from each MCP tool. Contains either: success=true with data payload, or success=false with error code and message.

## Constraints & Assumptions

### Constraints (Non-Negotiable)

- Tools MUST NOT hold any in-memory state between requests
- AI agents MUST NOT access the database directly - only through MCP tools
- All task mutations MUST occur exclusively through MCP tool invocations
- The existing Phase-2 Task schema and database MUST be reused without modification
- JWT-authenticated user context MUST be required for all tool operations

### Assumptions

- The MCP server will be invoked by an AI agent that has already validated the JWT and extracted user_id
- User authentication and JWT validation happen outside the MCP tool layer (in Spec-5)
- The Phase-2 database is available and contains the existing Task and User tables
- A single MCP server instance handles all tool requests (no distributed state concerns)
- Tool invocations are synchronous - the agent waits for a response before proceeding

### Out of Scope

- AI agent logic and natural language processing (Spec-5)
- Chat endpoint and conversation handling (Spec-5)
- Frontend UI components (Spec-6)
- Non-task-related MCP tools (e.g., user management, settings)
- Batch operations (bulk create/update/delete)
- Task filtering, sorting, or pagination in list_tasks
- Task descriptions, due dates, or other extended attributes

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All five MCP tools (`add_task`, `list_tasks`, `update_task`, `complete_task`, `delete_task`) are callable and return structured responses
- **SC-002**: 100% of tool invocations with valid parameters succeed and persist data correctly to the database
- **SC-003**: 100% of tool invocations by User A cannot access or modify User B's tasks (complete user isolation)
- **SC-004**: 100% of tool invocations with invalid parameters return structured error responses (no unhandled exceptions)
- **SC-005**: Tools remain stateless - server restart does not lose any data or affect subsequent tool behavior
- **SC-006**: Tool responses are deterministic - same input with same database state produces identical output
- **SC-007**: Hackathon evaluators can invoke each tool via MCP client and observe correct behavior within demonstration timeframe
