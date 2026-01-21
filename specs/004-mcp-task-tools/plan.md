# Implementation Plan: MCP Server & Task Tooling

**Branch**: `004-mcp-task-tools` | **Date**: 2026-01-20 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `specs/004-mcp-task-tools/spec.md`

## Summary

Implement a stateless MCP (Model Context Protocol) server that exposes five task management tools (`add_task`, `list_tasks`, `update_task`, `complete_task`, `delete_task`) for AI agent consumption. The server uses the Official MCP Python SDK (FastMCP) with Streamable HTTP transport, integrated into the existing FastAPI backend. All tools are stateless, persist data to the existing PostgreSQL database via the Phase-2 TaskService, and enforce user isolation through `user_id` parameter validation.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: FastAPI (existing), mcp[cli] 1.7.1 (new), SQLModel (existing)
**Storage**: Neon PostgreSQL (existing Phase-2 database)
**Testing**: pytest (existing infrastructure)
**Target Platform**: Linux/Windows server (development), Cloud deployment (production)
**Project Type**: Web application (backend extension)
**Performance Goals**: Tool responses < 2 seconds under normal load
**Constraints**: Stateless tools, no in-memory caching, user isolation enforced
**Scale/Scope**: Same as Phase-2 (multi-user todo app)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Verification |
|-----------|--------|--------------|
| I. Spec-Driven Development | PASS | Spec-4 created before planning |
| II. Zero Manual Coding | PASS | All implementation via Claude Code |
| III. Stateless Backend Design | PASS | MCP tools are stateless, no session storage |
| IV. Tool-Only AI Actions | PASS | This spec defines the tools agents will use |
| V. User Isolation and Security | PASS | All tools require user_id, enforce ownership |
| VI. Ordered Specification Execution | PASS | Spec-4 (MCP Tools) is first in Phase-3 sequence |

**Architecture Constraints Compliance**:
- [x] Backend: FastAPI - Using existing FastAPI app
- [x] MCP: Official MCP SDK - Using mcp[cli] 1.7.1
- [x] ORM: SQLModel - Reusing Phase-2 models
- [x] DB: Neon PostgreSQL - Reusing Phase-2 database
- [x] Auth: JWT context - user_id passed from authenticated agent

## Project Structure

### Documentation (this feature)

```text
specs/004-mcp-task-tools/
├── spec.md              # Feature specification
├── plan.md              # This file
├── research.md          # Phase 0: Technology research
├── data-model.md        # Phase 1: Entity definitions
├── quickstart.md        # Phase 1: Validation guide
├── contracts/
│   └── mcp-tools.md     # Phase 1: Tool API contracts
├── checklists/
│   └── requirements.md  # Spec quality checklist
└── tasks.md             # Phase 2: Implementation tasks (/sp.tasks)
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── main.py              # FastAPI app - mount MCP server
│   ├── mcp/                  # NEW: MCP server module
│   │   ├── __init__.py      # Module exports
│   │   ├── server.py        # FastMCP server instance
│   │   ├── tools.py         # Tool function definitions
│   │   └── schemas.py       # Response schemas (ToolResponse, ErrorDetail)
│   ├── models/
│   │   └── task.py          # Existing Task model (reused)
│   ├── services/
│   │   └── task.py          # Existing TaskService (reused)
│   ├── api/                  # Existing REST API (unchanged)
│   └── database.py          # Existing DB config (reused)
├── tests/
│   ├── mcp/                  # NEW: MCP tool tests
│   │   ├── test_tools.py    # Unit tests for tool functions
│   │   └── test_integration.py  # MCP protocol tests
│   └── ...
└── requirements.txt         # Add mcp[cli]
```

**Structure Decision**: Web application pattern (Option 2). MCP server added as new module within existing `backend/app/` structure. No changes to frontend required for Spec-4.

## Implementation Approach

### Phase 1: MCP Server Setup

1. **Add MCP dependency** to `requirements.txt`
2. **Create `app/mcp/` module** with package structure
3. **Initialize FastMCP server** in `server.py`
4. **Mount MCP server** on FastAPI at `/mcp` path

### Phase 2: Response Schema Definition

1. **Create Pydantic schemas** for ToolResponse, ErrorDetail, TaskData
2. **Define error codes** as constants
3. **Create helper functions** for success/error response construction

### Phase 3: Tool Implementation

For each tool (add_task, list_tasks, update_task, complete_task, delete_task):
1. **Define tool function** with `@mcp.tool()` decorator
2. **Add type hints** for parameters and return type
3. **Write docstring** for tool description
4. **Implement logic** calling existing TaskService
5. **Return structured response** using schema helpers

### Phase 4: Error Handling

1. **Validate input parameters** (UUID format, title length)
2. **Handle database exceptions** with SYSTEM_ERROR
3. **Handle not-found/unauthorized** with NOT_FOUND
4. **Ensure no internal details** in error messages

### Phase 5: Testing

1. **Unit tests** for each tool function (mocked DB)
2. **Integration tests** for MCP protocol compliance
3. **User isolation tests** for cross-user access prevention

## Key Design Decisions

### 1. MCP Server Integration

**Decision**: Mount FastMCP as ASGI sub-application on FastAPI

**Rationale**:
- Single deployment unit with existing backend
- Shared database session management
- Simplified infrastructure

**Alternative Rejected**: Separate MCP server process - adds deployment complexity without benefit

### 2. User Authentication Flow

**Decision**: MCP tools receive `user_id` as parameter, not JWT

**Rationale**:
- MCP tools are stateless - no token storage
- JWT validation happens in agent layer (Spec-5)
- Clean separation of concerns: tools handle data, agent handles auth

**Alternative Rejected**: JWT validation in MCP tools - violates stateless principle, duplicates auth logic

### 3. Error Response Strategy

**Decision**: Return NOT_FOUND for both missing and unauthorized resources

**Rationale**:
- Prevents task ID enumeration attacks
- Simplifies error handling for agents
- Standard security practice

**Alternative Rejected**: Distinct UNAUTHORIZED error - exposes existence of other users' tasks

## Dependencies

### New Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| mcp[cli] | 1.7.1 | Official MCP Python SDK with CLI tools |

### Existing Dependencies (Reused)

| Package | Purpose |
|---------|---------|
| fastapi | Web framework, ASGI mounting |
| sqlmodel | ORM, Task model |
| uvicorn | ASGI server |
| psycopg2-binary | PostgreSQL driver |

## Risks and Mitigations

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| MCP SDK version incompatibility | Low | High | Pin version in requirements, test before upgrade |
| Performance regression from MCP layer | Low | Medium | Benchmark tool response times, optimize if needed |
| Database connection pool exhaustion | Low | High | Use existing session management patterns |

## Success Criteria Mapping

| Success Criterion | Implementation Task |
|-------------------|---------------------|
| SC-001: All tools callable | Phase 3: Implement all 5 tools |
| SC-002: Valid params succeed | Phase 3: Tool logic + Phase 5: Tests |
| SC-003: User isolation | Phase 3: All queries filter by owner_id |
| SC-004: Invalid params error | Phase 4: Input validation |
| SC-005: Stateless operation | Architecture: No state storage |
| SC-006: Deterministic responses | Phase 2: Consistent schema |
| SC-007: Demo-ready | Phase 5: Integration tests pass |

## Next Steps

1. Run `/sp.tasks` to generate detailed implementation tasks
2. Execute tasks via Claude Code
3. Validate against quickstart.md checklist
4. Proceed to Spec-5 (AI Agent & Chat API)
