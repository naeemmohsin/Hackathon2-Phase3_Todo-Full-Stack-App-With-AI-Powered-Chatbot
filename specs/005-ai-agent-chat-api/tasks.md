# Tasks: AI Agent & Stateless Chat API

**Input**: Design documents from `/specs/005-ai-agent-chat-api/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/chat-api.yaml

**Tests**: Not explicitly requested in spec. Tests included in Phase 7 for validation.

**Organization**: Tasks grouped by user story to enable independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1-US5)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/app/` for source, `backend/tests/` for tests
- Based on plan.md structure

---

## Phase 1: Setup (Dependencies & Environment)

**Purpose**: Add OpenAI Agents SDK dependency and configure environment

- [x] T001 Add `openai-agents>=0.6.7` to backend/requirements.txt
- [x] T002 [P] Add OPENAI_API_KEY to backend/.env.example with documentation comment
- [x] T003 Verify package installation with `pip install -r backend/requirements.txt`

---

## Phase 2: Foundational (Data Models & Services)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Data Models

- [x] T004 [P] Create Conversation model in backend/app/models/conversation.py per data-model.md
- [x] T005 [P] Create Message model in backend/app/models/message.py per data-model.md
- [x] T006 Update backend/app/models/__init__.py to export Conversation and Message
- [x] T007 Update backend/app/models/user.py to add `conversations` relationship

### Chat Service

- [x] T008 Create backend/app/services/chat.py with ChatService class skeleton
- [x] T009 Implement `get_or_create_conversation(user_id, conversation_id)` in backend/app/services/chat.py
- [x] T010 Implement `get_conversation_history(conversation_id)` in backend/app/services/chat.py
- [x] T011 Implement `save_message(conversation_id, role, content, tool_calls)` in backend/app/services/chat.py
- [x] T012 Update backend/app/services/__init__.py to export ChatService

### Agent Module Setup

- [x] T013 Create backend/app/agent/__init__.py module with exports
- [x] T014 [P] Create ChatRequest, ChatResponse, ToolCallInfo schemas in backend/app/agent/schemas.py

**Checkpoint**: Foundation ready - data models exist, chat service can persist/retrieve messages

---

## Phase 3: User Story 1 - Send Chat Message (Priority: P1) 🎯 MVP

**Goal**: User sends a natural language message and receives agent response with MCP tool invocations

**Independent Test**: POST to `/api/{user_id}/chat` with message "What tasks do I have?" returns agent response with `list_tasks` tool call

### Implementation for User Story 1

- [x] T015 [US1] Create `@function_tool` wrapper for `add_task` in backend/app/agent/assistant.py
- [x] T016 [P] [US1] Create `@function_tool` wrapper for `list_tasks` in backend/app/agent/assistant.py
- [x] T017 [P] [US1] Create `@function_tool` wrapper for `update_task` in backend/app/agent/assistant.py
- [x] T018 [P] [US1] Create `@function_tool` wrapper for `complete_task` in backend/app/agent/assistant.py
- [x] T019 [P] [US1] Create `@function_tool` wrapper for `delete_task` in backend/app/agent/assistant.py
- [x] T020 [US1] Define Agent with name, instructions, and all 5 tools in backend/app/agent/assistant.py
- [x] T021 [US1] Implement `run_agent(user_id, messages)` async function in backend/app/agent/assistant.py
- [x] T022 [US1] Implement `extract_tool_calls(result)` helper to parse RunResult.new_items in backend/app/agent/assistant.py
- [x] T023 [US1] Create chat router in backend/app/api/chat.py with POST /api/{user_id}/chat endpoint
- [x] T024 [US1] Implement JWT authentication dependency in chat endpoint in backend/app/api/chat.py
- [x] T025 [US1] Implement user_id ownership validation (path param matches JWT user) in backend/app/api/chat.py
- [x] T026 [US1] Implement chat endpoint logic: create conversation, save user message, run agent in backend/app/api/chat.py
- [x] T027 [US1] Extract tool calls from agent result and save assistant response in backend/app/api/chat.py
- [x] T028 [US1] Return ChatResponse with conversation_id, response, tool_calls in backend/app/api/chat.py
- [x] T029 [US1] Update backend/app/routers/__init__.py to export chat_router
- [x] T030 [US1] Update backend/app/main.py to include chat router

**Checkpoint**: User can send chat message, agent invokes MCP tools, response returned with tool_calls

---

## Phase 4: User Story 2 - Continue Conversation (Priority: P1)

**Goal**: User continues existing conversation with context from prior messages

**Independent Test**: Send "Add task: Review PR", then follow up with "Mark it as done" using same conversation_id - agent understands context

### Implementation for User Story 2

- [x] T031 [US2] Modify chat endpoint to accept optional conversation_id in request body in backend/app/api/chat.py
- [x] T032 [US2] Implement conversation lookup and validation when conversation_id provided in backend/app/api/chat.py
- [x] T033 [US2] Implement history reconstruction: fetch all messages, build input_list for agent in backend/app/api/chat.py
- [x] T034 [US2] Ensure new conversation created when conversation_id not provided in backend/app/api/chat.py
- [x] T035 [US2] Return 404 when conversation_id not found or belongs to different user in backend/app/api/chat.py

**Checkpoint**: Multi-turn conversations work, agent has context from prior messages

---

## Phase 5: User Story 3 - Agent Tool Selection (Priority: P2)

**Goal**: Agent correctly interprets various phrasings and selects appropriate MCP tool

**Independent Test**: Messages like "finish task", "complete task", "mark as done" all invoke `complete_task` tool

### Implementation for User Story 3

- [x] T036 [US3] Enhance agent instructions with intent recognition examples in backend/app/agent/assistant.py
- [x] T037 [US3] Add examples for add_task phrasings ("create", "add", "new task") in agent instructions
- [x] T038 [US3] Add examples for list_tasks phrasings ("show", "list", "what tasks") in agent instructions
- [x] T039 [US3] Add examples for complete_task phrasings ("finish", "complete", "mark done") in agent instructions
- [x] T040 [US3] Add examples for update_task phrasings ("change", "rename", "update") in agent instructions
- [x] T041 [US3] Add examples for delete_task phrasings ("delete", "remove", "cancel") in agent instructions

**Checkpoint**: Agent correctly interprets various natural language phrasings

---

## Phase 6: User Story 4 - Error Handling (Priority: P2)

**Goal**: Graceful error handling with user-friendly messages, no internal details exposed

**Independent Test**: Ask to complete non-existent task, receive friendly error message (not stack trace)

### Implementation for User Story 4

- [x] T042 [US4] Add input validation for empty message (400 Bad Request) in backend/app/api/chat.py
- [x] T043 [US4] Handle MCP tool NOT_FOUND errors with user-friendly message in tool wrappers in backend/app/agent/assistant.py
- [x] T044 [US4] Handle MCP tool INVALID_INPUT errors with user-friendly message in tool wrappers in backend/app/agent/assistant.py
- [x] T045 [US4] Handle OpenAI API unavailability (503 Service Unavailable) in backend/app/api/chat.py
- [x] T046 [US4] Ensure error messages don't expose database schema or internal details in backend/app/api/chat.py
- [x] T047 [US4] Add try/except wrapper around agent execution with generic fallback message in backend/app/api/chat.py

**Checkpoint**: All error scenarios return appropriate HTTP status codes with safe messages

---

## Phase 7: User Story 5 - Conversation History Persistence (Priority: P2)

**Goal**: All messages persisted to database, conversations survive server restart

**Independent Test**: Send message, restart server, continue conversation with same ID - context preserved

### Implementation for User Story 5

- [x] T048 [US5] Ensure user message saved to database before agent execution in backend/app/api/chat.py
- [x] T049 [US5] Ensure assistant response with tool_calls saved after agent execution in backend/app/api/chat.py
- [x] T050 [US5] Verify messages stored in chronological order (order by created_at) in backend/app/services/chat.py
- [x] T051 [US5] Add conversation.updated_at timestamp update on new message in backend/app/services/chat.py

**Checkpoint**: Stateless design verified - history survives server restart

---

## Phase 8: Testing & Validation

**Purpose**: Comprehensive tests for chat functionality

- [x] T052 [P] Create backend/tests/test_chat.py with test fixtures
- [x] T053 [P] Test: Send message without conversation_id creates new conversation in backend/tests/test_chat.py
- [x] T054 [P] Test: Continue conversation with existing conversation_id has context in backend/tests/test_chat.py
- [x] T055 [P] Test: Agent invokes correct MCP tools for task operations in backend/tests/test_chat.py
- [x] T056 [P] Test: Invalid conversation_id returns 404 in backend/tests/test_chat.py
- [x] T057 [P] Test: Unauthenticated request returns 401 in backend/tests/test_chat.py
- [x] T058 [P] Test: Empty message returns 400 in backend/tests/test_chat.py
- [x] T059 Run all tests with `pytest backend/tests/test_chat.py -v`

---

## Phase 9: Polish & Integration Verification

**Purpose**: Final validation of stateless design and end-to-end functionality

- [x] T060 Verify conversation history survives server restart (manual E2E test)
- [x] T061 Verify tool calls correctly persisted and returned in response
- [x] T062 Test agent with various phrasings for each MCP tool
- [x] T063 [P] Run quickstart.md validation steps
- [x] T064 Update checklist.md with completion status

---

## Dependencies & Execution Order

### Phase Dependencies

```
Phase 1 (Setup)
    ↓
Phase 2 (Foundational) ← BLOCKS ALL USER STORIES
    ↓
┌───────────────────────────────────────────────────────────┐
│  Phase 3 (US1) → Phase 4 (US2) → Phase 5 (US3)           │
│       ↓              ↓              ↓                     │
│  Phase 6 (US4) depends on US1 endpoint                   │
│  Phase 7 (US5) depends on US1 endpoint                   │
└───────────────────────────────────────────────────────────┘
    ↓
Phase 8 (Testing) ← Depends on all user stories
    ↓
Phase 9 (Polish)
```

### User Story Dependencies

| Story | Depends On | Can Start After |
|-------|------------|-----------------|
| US1 (Send Chat Message) | Foundational | Phase 2 complete |
| US2 (Continue Conversation) | US1 | Phase 3 complete |
| US3 (Agent Tool Selection) | US1 | Phase 3 complete |
| US4 (Error Handling) | US1 | Phase 3 complete |
| US5 (History Persistence) | US1 | Phase 3 complete |

### Parallel Opportunities

**Within Phase 2 (Foundational)**:
- T004, T005, T014 can run in parallel (different files)

**Within Phase 3 (US1)**:
- T016, T017, T018, T019 can run in parallel (tool wrappers, same file but independent functions)

**Within Phase 8 (Testing)**:
- T052-T058 can all run in parallel (different test functions)

---

## Parallel Example: Phase 3 Tool Wrappers

```bash
# Launch all tool wrapper tasks together:
Task: "Create @function_tool wrapper for list_tasks in backend/app/agent/assistant.py"
Task: "Create @function_tool wrapper for update_task in backend/app/agent/assistant.py"
Task: "Create @function_tool wrapper for complete_task in backend/app/agent/assistant.py"
Task: "Create @function_tool wrapper for delete_task in backend/app/agent/assistant.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T003)
2. Complete Phase 2: Foundational (T004-T014)
3. Complete Phase 3: User Story 1 (T015-T030)
4. **STOP and VALIDATE**: Test chat endpoint with single message
5. Deploy/demo if ready - users can send messages and get responses

### Incremental Delivery

1. Setup + Foundational → Foundation ready
2. Add US1 → Test → Deploy (MVP - single turn chat)
3. Add US2 → Test → Deploy (multi-turn conversations)
4. Add US3 → Test → Deploy (better intent recognition)
5. Add US4 → Test → Deploy (robust error handling)
6. Add US5 → Test → Deploy (stateless persistence verified)
7. Polish → Final release

---

## Summary

| Phase | Tasks | Parallel Tasks | User Story |
|-------|-------|----------------|------------|
| 1: Setup | 3 | 1 | - |
| 2: Foundational | 11 | 3 | - |
| 3: US1 Send Chat | 16 | 4 | P1 |
| 4: US2 Continue Conversation | 5 | 0 | P1 |
| 5: US3 Agent Tool Selection | 6 | 0 | P2 |
| 6: US4 Error Handling | 6 | 0 | P2 |
| 7: US5 History Persistence | 4 | 0 | P2 |
| 8: Testing | 8 | 7 | - |
| 9: Polish | 5 | 1 | - |
| **Total** | **64** | **16** | **5 stories** |

---

## Notes

- [P] tasks = different files or independent functions, no dependencies
- [Story] label maps task to specific user story for traceability
- US1 is MVP - delivers core chat functionality
- US2 adds multi-turn context (critical for natural conversation)
- US3-US5 enhance quality but US1+US2 form minimum viable chat
- Verify tests pass after each phase before moving forward
- Commit after each task or logical group
