# Quickstart: MCP Server & Task Tooling

**Feature**: 004-mcp-task-tools
**Date**: 2026-01-20

## Prerequisites

- Python 3.11+
- Running Phase-2 backend with database configured
- Neon PostgreSQL database with existing Task/User tables

## Installation

```bash
cd backend

# Install MCP SDK
pip install "mcp[cli]"

# Verify installation
python -c "from mcp.server.fastmcp import FastMCP; print('MCP SDK installed')"
```

## Project Structure

After implementation, the backend will have this structure:

```
backend/
├── app/
│   ├── main.py              # FastAPI app (existing)
│   ├── mcp/                  # NEW: MCP server module
│   │   ├── __init__.py
│   │   ├── server.py        # FastMCP server instance
│   │   ├── tools.py         # Tool definitions
│   │   └── schemas.py       # Response schemas
│   ├── models/              # Existing Task/User models
│   ├── services/            # Existing TaskService
│   └── ...
└── requirements.txt         # Updated with mcp[cli]
```

## Running the Server

The MCP server runs as part of the FastAPI application:

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

MCP endpoint available at: `http://localhost:8000/mcp`

## Testing Tools Manually

### Using MCP Inspector (Development)

```bash
# Install MCP CLI tools
pip install "mcp[cli]"

# Connect to running server
mcp inspect http://localhost:8000/mcp
```

### Using curl (Protocol Testing)

```bash
# List available tools
curl -X POST http://localhost:8000/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc": "2.0", "method": "tools/list", "id": 1}'

# Call add_task tool
curl -X POST http://localhost:8000/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "tools/call",
    "params": {
      "name": "add_task",
      "arguments": {
        "title": "Test task",
        "user_id": "123e4567-e89b-12d3-a456-426614174000"
      }
    },
    "id": 2
  }'
```

## Verification Checklist

### 1. MCP Server Running
- [ ] Server starts without errors
- [ ] `/mcp` endpoint responds to requests
- [ ] `tools/list` returns 5 tools

### 2. Tool Functionality
- [ ] `add_task` creates task in database
- [ ] `list_tasks` returns only user's tasks
- [ ] `update_task` modifies task title
- [ ] `complete_task` toggles completion status
- [ ] `delete_task` removes task from database

### 3. User Isolation
- [ ] User A cannot see User B's tasks via `list_tasks`
- [ ] User A cannot update User B's task via `update_task`
- [ ] User A cannot complete User B's task via `complete_task`
- [ ] User A cannot delete User B's task via `delete_task`

### 4. Error Handling
- [ ] Empty title returns `INVALID_INPUT` error
- [ ] Non-existent task_id returns `NOT_FOUND` error
- [ ] Invalid UUID format returns `INVALID_INPUT` error
- [ ] Database errors return `SYSTEM_ERROR` (no internal details exposed)

## Integration with OpenAI Agents (Spec-5)

Once MCP tools are working, Spec-5 will integrate them with the agent:

```python
from agents import Agent
from agents.mcp import MCPServerStreamableHttp

async with MCPServerStreamableHttp(
    name="Todo Tools",
    params={"url": "http://localhost:8000/mcp"}
) as server:
    agent = Agent(
        name="Todo Assistant",
        mcp_servers=[server]
    )
    # Agent can now call add_task, list_tasks, etc.
```

## Troubleshooting

### MCP Server Not Starting
- Verify `mcp[cli]` is installed: `pip show mcp`
- Check for import errors in `app/mcp/server.py`

### Tools Not Appearing
- Verify tools are decorated with `@mcp.tool()`
- Check tool function has type hints and docstring

### Database Connection Errors
- Verify `DATABASE_URL` environment variable is set
- Check database is accessible from backend

### User Isolation Failures
- Verify all queries include `owner_id` filter
- Check `user_id` parameter is passed correctly to tools

## Next Steps

After completing Spec-4:
1. Run `/sp.tasks` to generate implementation tasks
2. Implement tasks via Claude Code
3. Validate against this quickstart checklist
4. Proceed to Spec-5 (AI Agent & Chat API)
