# Data Model: AI Agent & Stateless Chat API

**Feature**: 005-ai-agent-chat-api
**Date**: 2026-01-20

## Entity Relationship Diagram

```
┌──────────────┐       ┌──────────────────┐       ┌──────────────┐
│     User     │       │   Conversation   │       │    Message   │
├──────────────┤       ├──────────────────┤       ├──────────────┤
│ id (PK)      │──1:N──│ id (PK)          │──1:N──│ id (PK)      │
│ email        │       │ user_id (FK)     │       │ conversation │
│ password_hash│       │ created_at       │       │   _id (FK)   │
│ created_at   │       │ updated_at       │       │ role         │
│ updated_at   │       └──────────────────┘       │ content      │
└──────────────┘                                  │ tool_calls   │
       │                                          │ created_at   │
       │                                          └──────────────┘
       │
       └──1:N──┌──────────────┐
               │     Task     │
               ├──────────────┤
               │ id (PK)      │
               │ user_id (FK) │
               │ title        │
               │ completed    │
               │ created_at   │
               │ updated_at   │
               └──────────────┘
```

## Entities

### Conversation

Represents a chat session between a user and the AI assistant.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, default uuid4 | Unique conversation identifier |
| user_id | UUID | FK → User.id, NOT NULL, INDEX | Owner of the conversation |
| created_at | DateTime | NOT NULL, default now | When conversation started |
| updated_at | DateTime | NOT NULL, default now | Last activity timestamp |

**Indexes**:
- `ix_conversation_user_id` on `user_id` (filter by owner)
- `ix_conversation_updated_at` on `updated_at` (sort by recent)

**Relationships**:
- `user`: Many-to-One with User (owner)
- `messages`: One-to-Many with Message (conversation history)

**SQLModel Definition**:
```python
class Conversation(SQLModel, table=True):
    __tablename__ = "conversation"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="user.id", index=True, nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: "User" = Relationship(back_populates="conversations")
    messages: List["Message"] = Relationship(back_populates="conversation")
```

### Message

Represents a single message in a conversation (user or assistant).

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, default uuid4 | Unique message identifier |
| conversation_id | UUID | FK → Conversation.id, NOT NULL, INDEX | Parent conversation |
| role | String | NOT NULL, enum(user, assistant) | Message sender role |
| content | Text | NOT NULL | Message text content |
| tool_calls | JSON | NULL | Array of tool invocations (assistant only) |
| created_at | DateTime | NOT NULL, default now | When message was created |

**Indexes**:
- `ix_message_conversation_id` on `conversation_id` (filter by conversation)
- `ix_message_created_at` on `created_at` (chronological ordering)

**Relationships**:
- `conversation`: Many-to-One with Conversation (parent)

**SQLModel Definition**:
```python
class Message(SQLModel, table=True):
    __tablename__ = "message"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    conversation_id: uuid.UUID = Field(
        foreign_key="conversation.id", index=True, nullable=False
    )
    role: str = Field(nullable=False, max_length=20)  # "user" or "assistant"
    content: str = Field(nullable=False)
    tool_calls: Optional[dict] = Field(default=None, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    conversation: "Conversation" = Relationship(back_populates="messages")
```

## Validation Rules

### Conversation
- `user_id` must reference an existing User
- `user_id` cannot be changed after creation (immutable)

### Message
- `conversation_id` must reference an existing Conversation
- `role` must be either "user" or "assistant"
- `content` cannot be empty
- `tool_calls` is only populated for assistant messages
- Messages are append-only (no updates or deletes)

## Tool Calls JSON Schema

The `tool_calls` field stores an array of tool invocations:

```json
[
  {
    "tool": "add_task",
    "arguments": {
      "title": "buy groceries",
      "user_id": "550e8400-e29b-41d4-a716-446655440000"
    },
    "result": {
      "success": true,
      "data": {
        "id": "660e8400-e29b-41d4-a716-446655440001",
        "title": "buy groceries",
        "completed": false
      }
    }
  }
]
```

## State Transitions

### Conversation Lifecycle
```
[Created] ──message──► [Active] ──message──► [Active] ...
                           │
                           └── (no deletion, conversations persist)
```

### Message Append-Only
```
[New Message] ──validate──► [Persisted] (immutable)
```

## Migration Notes

- New tables: `conversation`, `message`
- No changes to existing `user` or `task` tables
- Add relationship on User model: `conversations: List["Conversation"]`
