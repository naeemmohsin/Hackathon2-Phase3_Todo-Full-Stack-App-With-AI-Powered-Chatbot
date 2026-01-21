"""AI Assistant module with OpenAI Agents SDK integration.

This module defines the AI agent that orchestrates MCP tool usage for
natural language todo management.
"""
import json
import logging
import os
from typing import List, Dict, Any

from dotenv import load_dotenv

# Configure logging
logger = logging.getLogger(__name__)

# Load environment variables from .env file
load_dotenv()

from openai import AsyncOpenAI
from agents import Agent, Runner, function_tool, set_default_openai_client, enable_verbose_stdout_logging

# Enable verbose logging for debugging
enable_verbose_stdout_logging()

# Initialize OpenAI client with API key from environment
# The openai-agents SDK uses this client for all operations
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("OPENAI_API_KEY environment variable is not set")

client = AsyncOpenAI(api_key=api_key)
set_default_openai_client(client)

from app.mcp.tools import (
    add_task as mcp_add_task,
    list_tasks as mcp_list_tasks,
    update_task as mcp_update_task,
    complete_task as mcp_complete_task,
    delete_task as mcp_delete_task,
)

# Agent system instructions
AGENT_INSTRUCTIONS = """You are a helpful AI assistant that helps users manage their todo tasks.
You have access to tools for managing tasks. Use them to help users:

## Available Actions & Example Phrasings:

### ADD TASK - Use add_task tool for:
- "add task", "create task", "new task"
- "remind me to...", "I need to..."
- "add to my list", "put on my todo"
- "create a reminder for...", "make a task for..."
- "add [something] to my tasks"

### LIST TASKS - Use list_tasks tool for:
- "show tasks", "list todos", "show my list"
- "what tasks do I have?", "what's on my list?"
- "show me my todos", "my tasks"
- "what do I need to do?", "what's pending?"

### COMPLETE TASK - Use complete_task tool for:
- "complete task", "finish task", "done with"
- "mark as done", "mark as complete", "mark [task] done"
- "I finished...", "I completed..."
- "check off...", "tick off..."

### UPDATE TASK - Use update_task tool for:
- "rename task", "change task", "update task"
- "modify task", "edit task"
- "change [old] to [new]", "rename [task] to..."

### DELETE TASK - Use delete_task tool for:
- "delete task", "remove task", "cancel task"
- "get rid of...", "remove from list"
- "delete [task]", "remove [task]"

## Guidelines:
1. Always confirm what action you took after using a tool
2. If a tool returns an error, explain it in simple terms without technical details
3. When listing tasks, present them in a clear, numbered format
4. If you need to identify a specific task (for complete/update/delete), first list the tasks to find the task_id
5. Be conversational and helpful
6. If the user mentions a task by name, search for it in the list to get the ID

## Important:
- You must use the provided tools to perform actions - do not make up task data
- The user_id is automatically provided to tools - you don't need to ask for it
- Task IDs are UUIDs - use the exact ID from list_tasks when referencing specific tasks
"""


def _format_tool_result(result: dict) -> str:
    """Format tool result with user-friendly error messages.

    Args:
        result: The raw result from MCP tool

    Returns:
        JSON string with result or user-friendly error
    """
    if not result.get("success") and result.get("error"):
        error = result["error"]
        code = error.get("code", "")
        message = error.get("message", "An error occurred")

        # Map error codes to user-friendly messages
        if code == "NOT_FOUND":
            return json.dumps({
                "success": False,
                "error": "I couldn't find that task. It may have been deleted or doesn't exist."
            })
        elif code == "INVALID_INPUT":
            return json.dumps({
                "success": False,
                "error": f"There was a problem with the input: {message}"
            })
        else:
            return json.dumps({
                "success": False,
                "error": "Something went wrong. Please try again."
            })

    return json.dumps(result)


@function_tool
def add_task(title: str, user_id: str) -> str:
    """Add a new task to the user's todo list.

    Args:
        title: The task title/description (what the user wants to remember or do)
        user_id: The user's unique identifier (provided automatically)

    Returns:
        JSON string with the created task details or error message
    """
    logger.info(f"add_task called: title={title}, user_id={user_id}")
    result = mcp_add_task(title=title, user_id=user_id)
    logger.debug(f"add_task result: {result}")
    return _format_tool_result(result)


@function_tool
def list_tasks(user_id: str) -> str:
    """List all tasks belonging to the user.

    Args:
        user_id: The user's unique identifier (provided automatically)

    Returns:
        JSON string with array of task objects or error message
    """
    logger.info(f"list_tasks called: user_id={user_id}")
    result = mcp_list_tasks(user_id=user_id)
    logger.debug(f"list_tasks result: {result}")
    return _format_tool_result(result)


@function_tool
def update_task(task_id: str, title: str, user_id: str) -> str:
    """Update the title of an existing task.

    Args:
        task_id: The UUID of the task to update (get from list_tasks)
        title: The new task title
        user_id: The user's unique identifier (provided automatically)

    Returns:
        JSON string with the updated task details or error message
    """
    result = mcp_update_task(task_id=task_id, title=title, user_id=user_id)
    return _format_tool_result(result)


@function_tool
def complete_task(task_id: str, user_id: str) -> str:
    """Mark a task as complete (or toggle completion status).

    Args:
        task_id: The UUID of the task to complete (get from list_tasks)
        user_id: The user's unique identifier (provided automatically)

    Returns:
        JSON string with the updated task details or error message
    """
    result = mcp_complete_task(task_id=task_id, user_id=user_id)
    return _format_tool_result(result)


@function_tool
def delete_task(task_id: str, user_id: str) -> str:
    """Delete a task permanently.

    Args:
        task_id: The UUID of the task to delete (get from list_tasks)
        user_id: The user's unique identifier (provided automatically)

    Returns:
        JSON string confirming deletion or error message
    """
    result = mcp_delete_task(task_id=task_id, user_id=user_id)
    return _format_tool_result(result)


# Create the agent with all tools
todo_agent = Agent(
    name="TodoAssistant",
    instructions=AGENT_INSTRUCTIONS,
    tools=[add_task, list_tasks, update_task, complete_task, delete_task],
    model="gpt-4o-mini",  # Use gpt-4o-mini for cost-effective operation
)


def extract_tool_calls(result) -> List[Dict[str, Any]]:
    """Extract tool call information from agent result.

    Args:
        result: The RunResult from Runner.run()

    Returns:
        List of tool call dictionaries with tool name, arguments, and result
    """
    tool_calls = []

    for item in result.new_items:
        # Check if this is a tool call item
        if hasattr(item, 'raw_item'):
            raw = item.raw_item
            # Check for function call structure
            if hasattr(raw, 'name') and hasattr(raw, 'arguments'):
                tool_call = {
                    "tool": raw.name,
                    "arguments": {},
                    "result": None,
                }
                # Parse arguments
                if raw.arguments:
                    try:
                        tool_call["arguments"] = json.loads(raw.arguments)
                    except (json.JSONDecodeError, TypeError):
                        tool_call["arguments"] = {"raw": str(raw.arguments)}

                # Get output if available
                if hasattr(item, 'output'):
                    try:
                        tool_call["result"] = json.loads(item.output) if item.output else None
                    except (json.JSONDecodeError, TypeError):
                        tool_call["result"] = item.output

                tool_calls.append(tool_call)

    return tool_calls


async def run_agent(user_id: str, messages: List[Dict[str, str]]) -> tuple[str, List[Dict[str, Any]]]:
    """Run the agent with conversation history and extract response.

    Args:
        user_id: The authenticated user's ID (passed to tools)
        messages: List of message dicts with 'role' and 'content' keys

    Returns:
        Tuple of (response_text, tool_calls)

    Raises:
        Exception: If agent execution fails
    """
    logger.info(f"run_agent called with user_id={user_id}, num_messages={len(messages)}")

    # Build conversation history context
    history_context = ""
    if len(messages) > 1:
        history_lines = []
        for msg in messages[:-1]:  # All except last message
            role = "User" if msg["role"] == "user" else "Assistant"
            history_lines.append(f"{role}: {msg['content']}")
        history_context = "\n\n## Previous Conversation:\n" + "\n".join(history_lines)

    # Get the last user message
    last_message = messages[-1]["content"] if messages else ""
    logger.info(f"Last message: {last_message[:100]}...")

    # Inject user_id and conversation history context into the agent instructions
    context_instructions = f"""{AGENT_INSTRUCTIONS}

IMPORTANT: The current user_id is: {user_id}
Always pass this user_id when calling any tool.{history_context}"""

    # Create a context-specific agent
    agent_with_context = Agent(
        name="TodoAssistant",
        instructions=context_instructions,
        tools=[add_task, list_tasks, update_task, complete_task, delete_task],
        model="gpt-4o-mini",  # Use gpt-4o-mini for cost-effective operation
    )

    logger.info("Starting Runner.run...")
    # Run the agent with just the last user message as input
    try:
        result = await Runner.run(agent_with_context, last_message)
        logger.info(f"Runner.run completed. final_output type: {type(result.final_output)}")
        logger.debug(f"Result new_items: {len(result.new_items) if result.new_items else 0}")
    except Exception as e:
        logger.error(f"Runner.run failed: {type(e).__name__}: {str(e)}", exc_info=True)
        raise

    # Extract the final response
    response_text = result.final_output if result.final_output else ""
    logger.info(f"Response text length: {len(response_text)}")

    # Extract tool calls
    tool_calls = extract_tool_calls(result)
    logger.info(f"Extracted {len(tool_calls)} tool calls")

    return response_text, tool_calls
