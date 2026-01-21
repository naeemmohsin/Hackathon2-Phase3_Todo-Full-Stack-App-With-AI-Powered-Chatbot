# Research: MCP Server & Task Tooling

**Feature**: 004-mcp-task-tools
**Date**: 2026-01-20
**Status**: Complete

## Executive Summary

This research resolves all technical unknowns for implementing the MCP Server with Task Tooling. The Official MCP Python SDK (v1.7.1) provides FastMCP, a high-level interface for building MCP servers with decorated tool functions. Integration with OpenAI Agents SDK uses the Streamable HTTP transport for production deployments.

## Research Tasks & Findings

### 1. MCP SDK Selection and Installation

**Decision**: Use Official MCP Python SDK (`mcp` package v1.7.1)

**Rationale**:
- Authored by Anthropic, maintained by Linux Foundation
- Implements full MCP specification
- Provides FastMCP for simplified server creation
- Built-in support for Streamable HTTP transport (required for agent integration)
- Type-safe tool definitions with automatic schema generation

**Alternatives Considered**:
- Custom MCP implementation: Rejected - unnecessary complexity, specification compliance risk
- Third-party SDKs: Rejected - less maintained, may lag behind spec updates

**Installation**:
```bash
pip install "mcp[cli]"
```

### 2. MCP Server Architecture

**Decision**: Use FastMCP with Streamable HTTP transport

**Rationale**:
- FastMCP provides decorator-based tool registration (`@mcp.tool()`)
- Streamable HTTP is the recommended production transport for remote agents
- Integrates cleanly with FastAPI via ASGI mounting
- Automatic type validation from Python type hints
- Docstrings become tool descriptions for LLM consumption

**Pattern**:
```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP(name="Todo Task Tools")

@mcp.tool()
async def add_task(title: str, user_id: str) -> dict:
    """Create a new task for the user."""
    # Implementation
    return {"id": "...", "title": title, ...}
```

**Alternatives Considered**:
- stdio transport: Rejected - requires subprocess management, not suitable for web deployment
- SSE transport: Rejected - deprecated, replaced by Streamable HTTP

### 3. Tool Response Schema

**Decision**: Return structured dictionaries with consistent schema

**Rationale**:
- MCP SDK auto-serializes dict/Pydantic returns to JSON
- Consistent schema enables deterministic agent behavior
- Error responses use same structure with `success: false`

**Response Patterns**:
```python
# Success response
{"success": True, "data": {...task details...}}

# Error response
{"success": False, "error": {"code": "NOT_FOUND", "message": "Task not found"}}
```

**Error Codes**:
| Code | Description |
|------|-------------|
| `INVALID_INPUT` | Missing or malformed parameters |
| `NOT_FOUND` | Task ID does not exist |
| `UNAUTHORIZED` | User cannot access this resource |
| `SYSTEM_ERROR` | Database or internal failure |

### 4. Database Integration Strategy

**Decision**: Reuse Phase-2 SQLModel patterns with dedicated MCP service layer

**Rationale**:
- Phase-2 already has `Task` model, `TaskService`, and session management
- MCP tools call service layer, not direct DB access
- Ownership verification already implemented in `TaskService`
- No schema changes required

**Integration Pattern**:
```python
from app.database import get_db
from app.services.task import TaskService

@mcp.tool()
async def list_tasks(user_id: str) -> dict:
    with get_db() as db:
        service = TaskService(db)
        tasks = service.get_tasks_by_owner(user_id)
        return {"success": True, "data": [task.model_dump() for task in tasks]}
```

### 5. User Context Handling

**Decision**: Pass user_id as explicit tool parameter from agent

**Rationale**:
- MCP tools are stateless - no session or token storage
- JWT validation occurs in agent layer (Spec-5), not MCP layer
- Agent extracts user_id from validated JWT and passes to tools
- Tools validate ownership but don't authenticate

**Flow**:
1. User sends message → Chat API (Spec-5)
2. Chat API validates JWT → extracts user_id
3. Agent decides to call MCP tool → passes user_id parameter
4. MCP tool queries DB with user_id filter → returns result

### 6. FastAPI Integration

**Decision**: Mount MCP server as ASGI sub-application on FastAPI

**Rationale**:
- FastAPI supports ASGI mounting via `app.mount()`
- MCP server runs at dedicated path (e.g., `/mcp`)
- Shares process with existing REST API
- Single deployment unit

**Pattern**:
```python
# In main.py
from app.mcp.server import mcp_app

app = FastAPI()
app.mount("/mcp", mcp_app)
```

### 7. Testing Strategy

**Decision**: Unit tests for tools + integration tests for MCP protocol

**Rationale**:
- Tools are pure functions with DB dependency injection
- Unit tests mock DB session, verify logic
- Integration tests use MCP client to verify protocol compliance
- Existing pytest infrastructure reused

**Test Categories**:
1. **Unit**: Tool function returns correct response for valid/invalid input
2. **Integration**: MCP client can discover and invoke tools
3. **Ownership**: User A cannot access User B's tasks via any tool

## Technology Stack Summary

| Component | Technology | Version |
|-----------|------------|---------|
| MCP SDK | `mcp[cli]` | 1.7.1 |
| Server Pattern | FastMCP | (included in SDK) |
| Transport | Streamable HTTP | (included in SDK) |
| Web Framework | FastAPI | existing |
| ORM | SQLModel | existing |
| Database | Neon PostgreSQL | existing |

## Sources

- [Official MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP Documentation](https://modelcontextprotocol.io/docs/sdk)
- [OpenAI Agents SDK MCP Integration](https://openai.github.io/openai-agents-python/mcp/)
- [PyPI mcp Package](https://pypi.org/project/mcp/1.7.1/)

## Open Questions

None - all technical unknowns resolved.
