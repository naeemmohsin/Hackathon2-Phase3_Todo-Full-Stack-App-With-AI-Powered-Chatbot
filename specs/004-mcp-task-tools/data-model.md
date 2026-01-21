# Data Model: MCP Server & Task Tooling

**Feature**: 004-mcp-task-tools
**Date**: 2026-01-20

## Overview

This feature reuses the existing Phase-2 Task data model without modification. The MCP tools operate on the same `Task` entity stored in the Neon PostgreSQL database.

## Existing Entities (Reused from Phase-2)

### Task Entity

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | Primary Key, auto-generated | Unique task identifier |
| title | String | Required, 1-500 chars | Task description |
| is_completed | Boolean | Default: false | Completion status |
| owner_id | UUID | Foreign Key → User.id, indexed | Task owner |
| created_at | DateTime | Auto-generated | Creation timestamp |
| updated_at | DateTime | Auto-updated | Last modification timestamp |

**Relationships**:
- Task → User (Many-to-One via `owner_id`)

**Source**: `backend/app/models/task.py`

### User Entity (Reference Only)

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | User identifier (used as owner_id) |
| email | String | User email |

**Note**: MCP tools receive `user_id` as a parameter; they do not manage User entities.

## New Entities (MCP Layer)

### ToolResponse Schema

Standard response wrapper for all MCP tool outputs.

| Field | Type | Description |
|-------|------|-------------|
| success | Boolean | Operation success indicator |
| data | Object (nullable) | Result payload on success |
| error | ErrorDetail (nullable) | Error details on failure |

### ErrorDetail Schema

| Field | Type | Description |
|-------|------|-------------|
| code | String | Machine-readable error code |
| message | String | Human-readable error message |

**Error Codes**:
- `INVALID_INPUT` - Missing or malformed parameters
- `NOT_FOUND` - Task does not exist
- `UNAUTHORIZED` - User cannot access resource
- `SYSTEM_ERROR` - Internal failure

### TaskData Schema

Serialized task for tool responses.

| Field | Type | Description |
|-------|------|-------------|
| id | String (UUID) | Task identifier |
| title | String | Task title |
| is_completed | Boolean | Completion status |
| owner_id | String (UUID) | Owner identifier |
| created_at | String (ISO 8601) | Creation timestamp |
| updated_at | String (ISO 8601) | Last update timestamp |

## State Transitions

### Task Lifecycle

```
[Created] ──────────────────────────────────────────→ [Deleted]
    │                                                      ↑
    │                                                      │
    ↓                                                      │
[Active] ←──── toggle ────→ [Completed] ───── delete ─────┘
    │              ↑              │
    └── update ────┴── update ────┘
```

**Transitions via MCP Tools**:
| From State | Tool | To State |
|------------|------|----------|
| (none) | add_task | Active |
| Active | complete_task | Completed |
| Completed | complete_task | Active |
| Active/Completed | update_task | Active/Completed (title changed) |
| Active/Completed | delete_task | (deleted) |

## Validation Rules

### add_task
- `title`: Required, 1-500 characters, non-empty after trim
- `user_id`: Required, valid UUID format

### update_task
- `task_id`: Required, valid UUID, must exist, user must own
- `title`: Required, 1-500 characters, non-empty after trim
- `user_id`: Required, valid UUID format

### complete_task
- `task_id`: Required, valid UUID, must exist, user must own
- `user_id`: Required, valid UUID format

### delete_task
- `task_id`: Required, valid UUID, must exist, user must own
- `user_id`: Required, valid UUID format

### list_tasks
- `user_id`: Required, valid UUID format

## Database Access Patterns

All MCP tools use the existing `TaskService` methods:

| Tool | Service Method | Query Pattern |
|------|----------------|---------------|
| add_task | `create_task(title, owner_id)` | INSERT with owner_id |
| list_tasks | `get_tasks_by_owner(owner_id)` | SELECT WHERE owner_id = ? |
| update_task | `update_task(task_id, owner_id, title)` | UPDATE WHERE id = ? AND owner_id = ? |
| complete_task | `toggle_task(task_id, owner_id)` | UPDATE WHERE id = ? AND owner_id = ? |
| delete_task | `delete_task(task_id, owner_id)` | DELETE WHERE id = ? AND owner_id = ? |

**Note**: All queries include `owner_id` filter for user isolation.
