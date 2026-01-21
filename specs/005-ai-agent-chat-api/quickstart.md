# Quickstart: AI Agent & Stateless Chat API

**Feature**: 005-ai-agent-chat-api
**Date**: 2026-01-20

## Prerequisites

- Python 3.11+
- Existing Phase-2 backend running
- OpenAI API key
- PostgreSQL database (Neon)

## Installation

### 1. Add Dependencies

Add to `backend/requirements.txt`:

```
openai-agents>=0.6.7
```

Install:

```bash
cd backend
pip install -r requirements.txt
```

### 2. Environment Variables

Add to `.env`:

```env
OPENAI_API_KEY=sk-your-openai-api-key
```

## Quick Verification

### 1. Start the Server

```bash
cd backend
uvicorn app.main:app --reload
```

### 2. Authenticate

```bash
# Get JWT token (use existing Phase-2 auth)
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "password123"}'

# Response: {"access_token": "eyJ...", "user": {"id": "550e8400-..."}}
```

### 3. Send Chat Message

```bash
# Replace USER_ID and TOKEN with actual values
curl -X POST http://localhost:8000/api/{USER_ID}/chat \
  -H "Authorization: Bearer {TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{"message": "What tasks do I have?"}'
```

Expected response:

```json
{
  "conversation_id": "660e8400-e29b-41d4-a716-446655440001",
  "response": "You don't have any tasks yet. Would you like me to add one?",
  "tool_calls": [
    {
      "tool": "list_tasks",
      "arguments": {"user_id": "550e8400-..."},
      "result": {"success": true, "data": []}
    }
  ]
}
```

### 4. Add a Task via Chat

```bash
curl -X POST http://localhost:8000/api/{USER_ID}/chat \
  -H "Authorization: Bearer {TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Add a task to buy groceries",
    "conversation_id": "660e8400-e29b-41d4-a716-446655440001"
  }'
```

Expected response:

```json
{
  "conversation_id": "660e8400-e29b-41d4-a716-446655440001",
  "response": "I've added 'buy groceries' to your task list.",
  "tool_calls": [
    {
      "tool": "add_task",
      "arguments": {"title": "buy groceries", "user_id": "550e8400-..."},
      "result": {"success": true, "data": {"id": "...", "title": "buy groceries", "completed": false}}
    }
  ]
}
```

## Code Structure

```
backend/app/
├── agent/
│   ├── __init__.py      # Module exports
│   ├── assistant.py     # Agent definition and tools
│   └── schemas.py       # Request/response models
├── models/
│   ├── conversation.py  # Conversation SQLModel
│   └── message.py       # Message SQLModel
├── services/
│   └── chat.py          # Chat service (history, persistence)
└── routers/
    └── chat.py          # Chat API endpoint
```

## Key Implementation Notes

1. **Stateless Design**: No conversation state in memory. History reconstructed from DB per request.

2. **Tool Wrapping**: MCP tools wrapped as `@function_tool` for OpenAI Agents SDK.

3. **User Isolation**: JWT validated at endpoint, user_id passed to all tools.

4. **Error Handling**: Tool errors converted to user-friendly messages.

## Testing

```bash
# Run tests
cd backend
pytest tests/test_chat.py -v
```

## Common Issues

### "OPENAI_API_KEY not set"
Ensure `.env` contains valid OpenAI API key.

### "Conversation not found"
- Check that conversation_id is valid UUID
- Check that conversation belongs to authenticated user

### "AI service temporarily unavailable"
- OpenAI API may be rate-limited or down
- Check API key validity
- Retry after a few seconds
