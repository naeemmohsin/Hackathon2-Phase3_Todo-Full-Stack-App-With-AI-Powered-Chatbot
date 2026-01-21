# Data Model: ChatKit Frontend & Conversational UX

**Feature Branch**: `006-chatkit-frontend-ux`
**Created**: 2026-01-20

## Overview

This document defines the frontend data model for the chat interface. These TypeScript types will be added to `frontend/src/lib/types.ts` to extend the existing type definitions.

## Entities

### Message

Represents a single chat message in the conversation.

```typescript
export interface Message {
  id: string;                    // UUID or temp ID for optimistic updates
  role: 'user' | 'assistant';    // Message author
  content: string;               // Message text
  timestamp: string;             // ISO 8601 datetime
  tool_calls?: ToolCall[];       // Optional: tools invoked (assistant only)
  status?: 'sending' | 'sent' | 'error'; // For optimistic UI updates
}
```

**Validation Rules**:
- `role` must be either 'user' or 'assistant'
- `content` must be non-empty string
- `timestamp` must be valid ISO 8601 format
- `tool_calls` only present for assistant messages

### ToolCall

Represents a single MCP tool invocation by the assistant.

```typescript
export interface ToolCall {
  tool: string;                  // Tool name (e.g., 'add_task', 'list_tasks')
  arguments: Record<string, unknown>; // Tool input parameters
  result: ToolResult;            // Tool execution result
}

export interface ToolResult {
  success: boolean;              // Whether tool executed successfully
  data?: unknown;                // Tool output data (if success)
  error?: string;                // Error message (if failure)
}
```

### ChatRequest

Request payload for sending a chat message.

```typescript
export interface ChatRequest {
  message: string;               // User's message text
  conversation_id?: string;      // Optional: continue existing conversation
}
```

**Validation Rules**:
- `message` must be non-empty string (trimmed)
- `conversation_id` if provided, must be valid UUID format

### ChatResponse

Response payload from the chat API.

```typescript
export interface ChatResponse {
  conversation_id: string;       // Conversation UUID (new or existing)
  response: string;              // Assistant's text response
  tool_calls: ToolCall[];        // Array of tool invocations (may be empty)
}
```

### ConversationState

Frontend state for managing the chat UI.

```typescript
export interface ConversationState {
  conversationId: string | null; // Current conversation ID
  messages: Message[];           // All messages in conversation
  isLoading: boolean;            // Whether waiting for API response
  error: string | null;          // Current error message
}
```

## State Transitions

```
Initial State:
  conversationId: null
  messages: []
  isLoading: false
  error: null

User Sends Message:
  → Add user message to messages (status: 'sending')
  → Set isLoading: true
  → Clear error

API Response Success:
  → Update user message status to 'sent'
  → Add assistant message to messages
  → Update conversationId (if new)
  → Set isLoading: false

API Response Error:
  → Update user message status to 'error'
  → Set error message
  → Set isLoading: false

Start New Conversation:
  → Reset to Initial State
  → Clear localStorage conversation_id
```

## Relationships

```
Conversation (1) ←→ (N) Message
Message (1) ←→ (N) ToolCall (optional, assistant only)
ToolCall (1) ←→ (1) ToolResult
```

## LocalStorage Schema

```typescript
// Key: 'chat_conversation_id'
// Value: string (UUID) or null

// Example:
localStorage.setItem('chat_conversation_id', 'a1b2c3d4-e5f6-7890-abcd-ef1234567890');
```

## Type File Location

All types will be added to: `frontend/src/lib/types.ts`

```typescript
// === Chat types (Spec-6) ===

export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  tool_calls?: ToolCall[];
  status?: 'sending' | 'sent' | 'error';
}

export interface ToolCall {
  tool: string;
  arguments: Record<string, unknown>;
  result: ToolResult;
}

export interface ToolResult {
  success: boolean;
  data?: unknown;
  error?: string;
}

export interface ChatRequest {
  message: string;
  conversation_id?: string;
}

export interface ChatResponse {
  conversation_id: string;
  response: string;
  tool_calls: ToolCall[];
}
```
