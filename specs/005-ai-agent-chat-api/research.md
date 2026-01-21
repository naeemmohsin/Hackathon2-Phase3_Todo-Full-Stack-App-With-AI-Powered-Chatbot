# Research: AI Agent & Stateless Chat API

**Feature**: 005-ai-agent-chat-api
**Date**: 2026-01-20

## Research Topics

### 1. OpenAI Agents SDK Integration

**Decision**: Use `openai-agents` package (v0.6.7) with `@function_tool` decorator for tool registration.

**Rationale**:
- Official OpenAI SDK with built-in tool schema generation
- Automatic docstring parsing for tool descriptions
- Type-safe parameter validation via Pydantic
- Native async support aligns with FastAPI

**Alternatives Considered**:
- LangChain: Too heavy for single-agent use case
- Raw OpenAI API: Would require manual tool schema definition
- Anthropic Claude: Different API patterns, not specified in requirements

**Key Integration Points**:
```python
from agents import Agent, Runner, function_tool

@function_tool
async def add_task(title: str, user_id: str) -> str:
    """Add a new task for the user."""
    # Implementation calls MCP tool
    pass

agent = Agent(
    name="TodoAssistant",
    instructions="You help users manage their todo tasks...",
    tools=[add_task, list_tasks, update_task, complete_task, delete_task]
)

result = await Runner.run(agent, user_message)
```

### 2. Conversation History Management

**Decision**: Manual history reconstruction from database per request (no SDK sessions).

**Rationale**:
- Constitution mandates stateless backend (no in-memory state)
- SDK's SQLiteSession stores locally, not in our PostgreSQL
- Full control over persistence and user isolation
- Survives server restarts by design

**Alternatives Considered**:
- SQLiteSession: Local file storage, doesn't integrate with existing DB
- OpenAIConversationsSession: Server-managed, less control
- In-memory caching: Violates stateless principle

**Implementation Pattern**:
```python
# Reconstruct history from DB
messages = await get_conversation_messages(conversation_id)
input_list = [{"role": m.role, "content": m.content} for m in messages]
input_list.append({"role": "user", "content": new_message})

# Run agent with full history
result = await Runner.run(agent, input_list)
```

### 3. Tool Call Extraction

**Decision**: Extract tool calls from `result.new_items` collection.

**Rationale**:
- RunResult.new_items contains all generated items including tool calls
- Each item has type information to identify ToolCallItem vs MessageOutputItem
- Provides full transparency on agent actions

**Implementation Pattern**:
```python
tool_calls = []
for item in result.new_items:
    if hasattr(item, 'raw_item') and hasattr(item.raw_item, 'name'):
        tool_calls.append({
            "tool": item.raw_item.name,
            "arguments": item.raw_item.arguments,
            "result": getattr(item, 'output', None)
        })
```

### 4. MCP Tool Wrapping

**Decision**: Wrap existing MCP tools as `@function_tool` decorated functions.

**Rationale**:
- MCP tools already implemented in Spec-4
- Agent SDK needs function_tool format
- Wrapper functions call MCP tools internally
- Preserves separation of concerns

**Alternatives Considered**:
- Direct MCP server integration: SDK supports this but adds complexity
- Reimplement tools: Duplication, violates DRY principle

**Implementation Pattern**:
```python
from app.mcp.tools import add_task as mcp_add_task

@function_tool
async def add_task(title: str, user_id: str) -> str:
    """Add a new task to the user's todo list.

    Args:
        title: The task title/description
        user_id: The user's unique identifier
    """
    result = await mcp_add_task(title=title, user_id=user_id)
    return json.dumps(result)
```

### 5. Error Handling Strategy

**Decision**: Catch tool errors and return user-friendly messages.

**Rationale**:
- MCP tools return structured error responses
- Agent should interpret errors and communicate naturally
- No internal details exposed to users

**Implementation Pattern**:
```python
@function_tool(failure_error_function=custom_error_handler)
async def complete_task(task_id: str, user_id: str) -> str:
    result = await mcp_complete_task(task_id=task_id, user_id=user_id)
    if not result.get("success"):
        error = result.get("error", {})
        return f"Could not complete task: {error.get('message', 'Unknown error')}"
    return json.dumps(result)
```

### 6. Authentication Flow

**Decision**: Validate JWT at endpoint level, extract user_id, pass to tools.

**Rationale**:
- Consistent with Phase-2 auth patterns
- User isolation enforced at API boundary
- Tools receive verified user_id

**Implementation**:
```python
@router.post("/api/{user_id}/chat")
async def chat(
    user_id: str,
    request: ChatRequest,
    current_user: User = Depends(get_current_user)
):
    if str(current_user.id) != user_id:
        raise HTTPException(status_code=404, detail="Conversation not found")
    # Process chat with verified user_id
```

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| openai-agents | >=0.6.7 | Agent orchestration SDK |
| openai | >=1.0.0 | Underlying API client (peer dependency) |

## Sources

- [OpenAI Agents SDK Documentation](https://openai.github.io/openai-agents-python/)
- [OpenAI Agents SDK GitHub](https://github.com/openai/openai-agents-python)
- [Running Agents Guide](https://openai.github.io/openai-agents-python/running_agents/)
- [Tools Reference](https://openai.github.io/openai-agents-python/ref/tool/)
- [Results Reference](https://openai.github.io/openai-agents-python/ref/result/)
