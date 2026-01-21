# Tasks: MCP Server & Task Tooling

**Input**: Design documents from `specs/004-mcp-task-tools/`
**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/mcp-tools.md

**Tests**: Tests are NOT explicitly requested in the feature specification. Implementation tasks only.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/app/` for source, `backend/tests/` for tests
- All paths relative to repository root

---

## Phase 1: Setup (Project Initialization)

**Purpose**: Add MCP dependency and create module structure

- [x] T001 Add mcp[cli] dependency to backend/requirements.txt
- [x] T002 Create MCP module directory structure at backend/app/mcp/__init__.py
- [x] T003 [P] Create FastMCP server instance in backend/app/mcp/server.py
- [x] T004 [P] Create response schemas (ToolResponse, ErrorDetail, TaskData) in backend/app/mcp/schemas.py

**Checkpoint**: MCP module exists with server instance and schemas defined

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**CRITICAL**: No user story work can begin until this phase is complete

- [x] T005 Create error code constants (INVALID_INPUT, NOT_FOUND, SYSTEM_ERROR) in backend/app/mcp/schemas.py
- [x] T006 Create success_response() helper function in backend/app/mcp/schemas.py
- [x] T007 Create error_response() helper function in backend/app/mcp/schemas.py
- [x] T008 Create validate_uuid() helper function in backend/app/mcp/schemas.py
- [x] T009 Create validate_title() helper function for 1-500 char validation in backend/app/mcp/schemas.py
- [x] T010 Mount MCP server on FastAPI at /mcp path in backend/app/main.py
- [x] T011 Verify MCP server starts without errors by running uvicorn

**Checkpoint**: Foundation ready - MCP server mounted, schemas defined, helpers available. User story implementation can now begin.

---

## Phase 3: User Story 1 - AI Agent Creates Task (Priority: P1)

**Goal**: Implement `add_task` MCP tool that creates a new task for the authenticated user

**Independent Test**: Invoke `add_task` with valid title and user_id, verify task appears in database with correct ownership

### Implementation for User Story 1

- [x] T012 [US1] Create add_task tool function with @mcp.tool() decorator in backend/app/mcp/tools.py
- [x] T013 [US1] Add type hints for add_task parameters (title: str, user_id: str) in backend/app/mcp/tools.py
- [x] T014 [US1] Add docstring describing add_task tool for LLM consumption in backend/app/mcp/tools.py
- [x] T015 [US1] Implement input validation for add_task (validate UUID, validate title length) in backend/app/mcp/tools.py
- [x] T016 [US1] Implement database integration calling TaskService.create_task() in backend/app/mcp/tools.py
- [x] T017 [US1] Implement error handling for add_task (INVALID_INPUT, SYSTEM_ERROR) in backend/app/mcp/tools.py
- [x] T018 [US1] Return structured ToolResponse with TaskData from add_task in backend/app/mcp/tools.py

**Checkpoint**: add_task tool is callable, creates tasks in database, returns structured response

---

## Phase 4: User Story 2 - AI Agent Lists User Tasks (Priority: P1)

**Goal**: Implement `list_tasks` MCP tool that retrieves all tasks for the authenticated user

**Independent Test**: Create several tasks for a user, invoke `list_tasks`, verify only that user's tasks are returned

### Implementation for User Story 2

- [x] T019 [US2] Create list_tasks tool function with @mcp.tool() decorator in backend/app/mcp/tools.py
- [x] T020 [US2] Add type hints for list_tasks parameters (user_id: str) in backend/app/mcp/tools.py
- [x] T021 [US2] Add docstring describing list_tasks tool for LLM consumption in backend/app/mcp/tools.py
- [x] T022 [US2] Implement input validation for list_tasks (validate UUID format) in backend/app/mcp/tools.py
- [x] T023 [US2] Implement database integration calling TaskService.get_tasks_by_owner() in backend/app/mcp/tools.py
- [x] T024 [US2] Implement error handling for list_tasks (INVALID_INPUT, SYSTEM_ERROR) in backend/app/mcp/tools.py
- [x] T025 [US2] Return structured ToolResponse with TaskData array (empty array if no tasks) in backend/app/mcp/tools.py

**Checkpoint**: list_tasks tool is callable, returns only authenticated user's tasks, handles empty list case

---

## Phase 5: User Story 3 - AI Agent Updates Task Title (Priority: P2)

**Goal**: Implement `update_task` MCP tool that modifies a task's title with ownership verification

**Independent Test**: Create a task, invoke `update_task` with new title, verify title change persists

### Implementation for User Story 3

- [x] T026 [US3] Create update_task tool function with @mcp.tool() decorator in backend/app/mcp/tools.py
- [x] T027 [US3] Add type hints for update_task parameters (task_id: str, title: str, user_id: str) in backend/app/mcp/tools.py
- [x] T028 [US3] Add docstring describing update_task tool for LLM consumption in backend/app/mcp/tools.py
- [x] T029 [US3] Implement input validation for update_task (validate UUIDs, validate title) in backend/app/mcp/tools.py
- [x] T030 [US3] Implement ownership verification before update in backend/app/mcp/tools.py
- [x] T031 [US3] Implement database integration calling TaskService.update_task() in backend/app/mcp/tools.py
- [x] T032 [US3] Implement error handling for update_task (NOT_FOUND, INVALID_INPUT, SYSTEM_ERROR) in backend/app/mcp/tools.py
- [x] T033 [US3] Return structured ToolResponse with updated TaskData in backend/app/mcp/tools.py

**Checkpoint**: update_task tool is callable, verifies ownership, updates title, returns structured response

---

## Phase 6: User Story 4 - AI Agent Completes Task (Priority: P2)

**Goal**: Implement `complete_task` MCP tool that toggles task completion status with ownership verification

**Independent Test**: Create incomplete task, invoke `complete_task`, verify is_completed changes to true

### Implementation for User Story 4

- [x] T034 [US4] Create complete_task tool function with @mcp.tool() decorator in backend/app/mcp/tools.py
- [x] T035 [US4] Add type hints for complete_task parameters (task_id: str, user_id: str) in backend/app/mcp/tools.py
- [x] T036 [US4] Add docstring describing complete_task tool for LLM consumption in backend/app/mcp/tools.py
- [x] T037 [US4] Implement input validation for complete_task (validate UUIDs) in backend/app/mcp/tools.py
- [x] T038 [US4] Implement ownership verification before toggle in backend/app/mcp/tools.py
- [x] T039 [US4] Implement database integration calling TaskService.toggle_task() in backend/app/mcp/tools.py
- [x] T040 [US4] Implement error handling for complete_task (NOT_FOUND, INVALID_INPUT, SYSTEM_ERROR) in backend/app/mcp/tools.py
- [x] T041 [US4] Return structured ToolResponse with updated TaskData showing new completion status in backend/app/mcp/tools.py

**Checkpoint**: complete_task tool is callable, verifies ownership, toggles status, returns structured response

---

## Phase 7: User Story 5 - AI Agent Deletes Task (Priority: P3)

**Goal**: Implement `delete_task` MCP tool that permanently removes a task with ownership verification

**Independent Test**: Create a task, invoke `delete_task`, verify task no longer exists in database

### Implementation for User Story 5

- [x] T042 [US5] Create delete_task tool function with @mcp.tool() decorator in backend/app/mcp/tools.py
- [x] T043 [US5] Add type hints for delete_task parameters (task_id: str, user_id: str) in backend/app/mcp/tools.py
- [x] T044 [US5] Add docstring describing delete_task tool for LLM consumption in backend/app/mcp/tools.py
- [x] T045 [US5] Implement input validation for delete_task (validate UUIDs) in backend/app/mcp/tools.py
- [x] T046 [US5] Implement ownership verification before delete in backend/app/mcp/tools.py
- [x] T047 [US5] Implement database integration calling TaskService.delete_task() in backend/app/mcp/tools.py
- [x] T048 [US5] Implement error handling for delete_task (NOT_FOUND, INVALID_INPUT, SYSTEM_ERROR) in backend/app/mcp/tools.py
- [x] T049 [US5] Return structured ToolResponse with deletion confirmation in backend/app/mcp/tools.py

**Checkpoint**: delete_task tool is callable, verifies ownership, removes task, returns structured response

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Final validation and documentation

- [x] T050 Verify all 5 tools appear in MCP tools/list response
- [x] T051 Test user isolation: User A cannot access User B's tasks via any tool
- [x] T052 Verify error responses do not expose database internals
- [x] T053 Run quickstart.md validation checklist
- [x] T054 Update backend/requirements.txt if any additional dependencies were needed

**Checkpoint**: All tools working, user isolation verified, ready for Spec-5 integration

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies - can start immediately
- **Phase 2 (Foundational)**: Depends on Phase 1 - BLOCKS all user stories
- **Phase 3-7 (User Stories)**: All depend on Phase 2 completion
  - US1 and US2 can run in parallel (both P1, independent)
  - US3 and US4 can run in parallel after US1/US2 (both P2)
  - US5 can run after US3/US4 (P3)
- **Phase 8 (Polish)**: Depends on all user stories complete

### User Story Dependencies

| Story | Priority | Depends On | Can Parallel With |
|-------|----------|------------|-------------------|
| US1 (add_task) | P1 | Phase 2 | US2 |
| US2 (list_tasks) | P1 | Phase 2 | US1 |
| US3 (update_task) | P2 | Phase 2 | US4 |
| US4 (complete_task) | P2 | Phase 2 | US3 |
| US5 (delete_task) | P3 | Phase 2 | None |

### Within Each User Story

- Tool function creation → type hints → docstring → validation → DB integration → error handling → response

### Parallel Opportunities

- T003 and T004 (server.py and schemas.py) - different files
- T012-T018 (US1) can run parallel with T019-T025 (US2)
- T026-T033 (US3) can run parallel with T034-T041 (US4)

---

## Parallel Example: Phase 1 Setup

```bash
# Launch setup tasks in parallel:
Task: "Create FastMCP server instance in backend/app/mcp/server.py"
Task: "Create response schemas in backend/app/mcp/schemas.py"
```

## Parallel Example: P1 User Stories

```bash
# After Phase 2 complete, launch P1 stories in parallel:
Task: "Implement add_task tool (US1) in backend/app/mcp/tools.py"
Task: "Implement list_tasks tool (US2) in backend/app/mcp/tools.py"
```

---

## Implementation Strategy

### MVP First (User Stories 1-2 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (add_task)
4. Complete Phase 4: User Story 2 (list_tasks)
5. **STOP and VALIDATE**: Test add_task and list_tasks independently
6. Deploy/demo if ready - users can create and view tasks via AI

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add US1 (add_task) → Test independently → MVP increment
3. Add US2 (list_tasks) → Test independently → Full read capability
4. Add US3 (update_task) → Test independently → Edit capability
5. Add US4 (complete_task) → Test independently → Core todo functionality
6. Add US5 (delete_task) → Test independently → Full CRUD

### Single Developer Strategy

Execute in priority order:
1. Phase 1 → Phase 2 → Phase 3 (US1) → Phase 4 (US2) → validate
2. Phase 5 (US3) → Phase 6 (US4) → validate
3. Phase 7 (US5) → Phase 8 (Polish) → done

---

## Notes

- All tools share backend/app/mcp/tools.py file - coordinate task ordering
- Each tool follows same pattern: decorator → hints → docstring → validate → DB → error → response
- User isolation is critical - verify at each phase checkpoint
- Database session management uses existing Phase-2 patterns
- MCP server mounted at /mcp path on existing FastAPI app
