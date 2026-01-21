# MCP Tool Contracts: Task Tooling

**Feature**: 004-mcp-task-tools
**Protocol**: Model Context Protocol (MCP)
**Transport**: Streamable HTTP

## Server Configuration

**Server Name**: `todo-task-tools`
**Mount Path**: `/mcp`
**Base URL**: `http://localhost:8000/mcp` (development)

## Tool Definitions

### 1. add_task

**Description**: Create a new task for the authenticated user.

**Parameters**:
| Name | Type | Required | Description |
|------|------|----------|-------------|
| title | string | Yes | Task title (1-500 characters) |
| user_id | string | Yes | UUID of the authenticated user |

**Returns**: ToolResponse with TaskData

**Success Response**:
```json
{
  "success": true,
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Buy groceries",
    "is_completed": false,
    "owner_id": "123e4567-e89b-12d3-a456-426614174000",
    "created_at": "2026-01-20T10:30:00Z",
    "updated_at": "2026-01-20T10:30:00Z"
  }
}
```

**Error Responses**:
```json
// Invalid input
{
  "success": false,
  "error": {
    "code": "INVALID_INPUT",
    "message": "Title must be 1-500 characters"
  }
}

// System error
{
  "success": false,
  "error": {
    "code": "SYSTEM_ERROR",
    "message": "Failed to create task"
  }
}
```

---

### 2. list_tasks

**Description**: Retrieve all tasks belonging to the authenticated user.

**Parameters**:
| Name | Type | Required | Description |
|------|------|----------|-------------|
| user_id | string | Yes | UUID of the authenticated user |

**Returns**: ToolResponse with TaskData array

**Success Response**:
```json
{
  "success": true,
  "data": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "title": "Buy groceries",
      "is_completed": false,
      "owner_id": "123e4567-e89b-12d3-a456-426614174000",
      "created_at": "2026-01-20T10:30:00Z",
      "updated_at": "2026-01-20T10:30:00Z"
    },
    {
      "id": "550e8400-e29b-41d4-a716-446655440001",
      "title": "Clean house",
      "is_completed": true,
      "owner_id": "123e4567-e89b-12d3-a456-426614174000",
      "created_at": "2026-01-20T09:00:00Z",
      "updated_at": "2026-01-20T11:00:00Z"
    }
  ]
}
```

**Empty List Response**:
```json
{
  "success": true,
  "data": []
}
```

---

### 3. update_task

**Description**: Update the title of an existing task owned by the user.

**Parameters**:
| Name | Type | Required | Description |
|------|------|----------|-------------|
| task_id | string | Yes | UUID of the task to update |
| title | string | Yes | New task title (1-500 characters) |
| user_id | string | Yes | UUID of the authenticated user |

**Returns**: ToolResponse with updated TaskData

**Success Response**:
```json
{
  "success": true,
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Buy groceries and milk",
    "is_completed": false,
    "owner_id": "123e4567-e89b-12d3-a456-426614174000",
    "created_at": "2026-01-20T10:30:00Z",
    "updated_at": "2026-01-20T12:00:00Z"
  }
}
```

**Error Responses**:
```json
// Task not found
{
  "success": false,
  "error": {
    "code": "NOT_FOUND",
    "message": "Task not found"
  }
}

// Not owner (treated as not found for security)
{
  "success": false,
  "error": {
    "code": "NOT_FOUND",
    "message": "Task not found"
  }
}

// Invalid input
{
  "success": false,
  "error": {
    "code": "INVALID_INPUT",
    "message": "Title must be 1-500 characters"
  }
}
```

---

### 4. complete_task

**Description**: Toggle the completion status of a task owned by the user.

**Parameters**:
| Name | Type | Required | Description |
|------|------|----------|-------------|
| task_id | string | Yes | UUID of the task to toggle |
| user_id | string | Yes | UUID of the authenticated user |

**Returns**: ToolResponse with updated TaskData

**Success Response** (toggled to completed):
```json
{
  "success": true,
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Buy groceries",
    "is_completed": true,
    "owner_id": "123e4567-e89b-12d3-a456-426614174000",
    "created_at": "2026-01-20T10:30:00Z",
    "updated_at": "2026-01-20T14:00:00Z"
  }
}
```

**Success Response** (toggled to incomplete):
```json
{
  "success": true,
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Buy groceries",
    "is_completed": false,
    "owner_id": "123e4567-e89b-12d3-a456-426614174000",
    "created_at": "2026-01-20T10:30:00Z",
    "updated_at": "2026-01-20T15:00:00Z"
  }
}
```

**Error Responses**:
```json
// Task not found or not owned
{
  "success": false,
  "error": {
    "code": "NOT_FOUND",
    "message": "Task not found"
  }
}
```

---

### 5. delete_task

**Description**: Permanently delete a task owned by the user.

**Parameters**:
| Name | Type | Required | Description |
|------|------|----------|-------------|
| task_id | string | Yes | UUID of the task to delete |
| user_id | string | Yes | UUID of the authenticated user |

**Returns**: ToolResponse with deletion confirmation

**Success Response**:
```json
{
  "success": true,
  "data": {
    "deleted": true,
    "task_id": "550e8400-e29b-41d4-a716-446655440000"
  }
}
```

**Error Responses**:
```json
// Task not found or not owned
{
  "success": false,
  "error": {
    "code": "NOT_FOUND",
    "message": "Task not found"
  }
}
```

## Common Error Codes

| Code | HTTP Equivalent | Description |
|------|-----------------|-------------|
| `INVALID_INPUT` | 400 | Request parameters are invalid or missing |
| `NOT_FOUND` | 404 | Resource does not exist or user lacks access |
| `UNAUTHORIZED` | 401 | User authentication required (missing user_id) |
| `SYSTEM_ERROR` | 500 | Internal server or database error |

## Security Notes

1. **User Isolation**: All tools require `user_id` parameter. Queries always filter by owner_id.
2. **Information Hiding**: "Not found" error is returned for both missing tasks and unauthorized access (prevents enumeration).
3. **No Direct Auth**: MCP tools do not validate JWT tokens. The calling agent (Spec-5) must validate tokens and extract `user_id` before tool invocation.
4. **Stateless**: No session or token storage in MCP layer. Each request is independent.

## Protocol Compliance

This server implements MCP specification with:
- Tool registration via `tools/list`
- Tool invocation via `tools/call`
- Structured responses per MCP protocol
- Streamable HTTP transport for agent connectivity
