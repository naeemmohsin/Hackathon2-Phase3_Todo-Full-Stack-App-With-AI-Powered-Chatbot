# API Contract: Chat Frontend Integration

**Feature Branch**: `006-chatkit-frontend-ux`
**Backend Spec**: Spec-5 (AI Agent & Stateless Chat API)
**Created**: 2026-01-20

## Overview

This document defines the API contract between the frontend chat UI and the backend chat API. The frontend consumes the Spec-5 API endpoints.

## Base URL

```
Development: http://localhost:8000
Production: {BACKEND_URL from environment}
```

## Authentication

All requests require JWT authentication via the `Authorization` header.

```http
Authorization: Bearer {jwt_token}
```

Token is retrieved from localStorage using the existing `getToken()` function from `lib/api.ts`.

## Endpoints

### POST /api/{user_id}/chat

Send a chat message and receive the assistant's response.

**Path Parameters**:
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | string (UUID) | Yes | ID of the authenticated user |

**Request Headers**:
```http
Content-Type: application/json
Authorization: Bearer {jwt_token}
```

**Request Body**:
```json
{
  "message": "What tasks do I have?",
  "conversation_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| message | string | Yes | User's natural language message (non-empty) |
| conversation_id | string (UUID) | No | ID of existing conversation to continue |

**Response (200 OK)**:
```json
{
  "conversation_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "response": "You have 3 tasks:\n1. Buy groceries\n2. Review PR\n3. Write docs",
  "tool_calls": [
    {
      "tool": "list_tasks",
      "arguments": { "user_id": "user-uuid" },
      "result": {
        "success": true,
        "data": [
          { "id": "t1", "title": "Buy groceries", "is_completed": false },
          { "id": "t2", "title": "Review PR", "is_completed": false },
          { "id": "t3", "title": "Write docs", "is_completed": false }
        ]
      }
    }
  ]
}
```

| Field | Type | Description |
|-------|------|-------------|
| conversation_id | string (UUID) | ID of the conversation (new or existing) |
| response | string | Assistant's natural language response |
| tool_calls | ToolCall[] | Array of MCP tools invoked (may be empty) |

**Error Responses**:

**400 Bad Request** - Invalid input
```json
{
  "detail": "Message cannot be empty"
}
```

**401 Unauthorized** - Invalid or expired JWT
```json
{
  "detail": "Invalid or expired token"
}
```

**404 Not Found** - Invalid conversation_id
```json
{
  "detail": "Conversation not found"
}
```

**503 Service Unavailable** - AI service down
```json
{
  "detail": "AI service temporarily unavailable. Please try again."
}
```

## Frontend API Client Functions

Add to `frontend/src/lib/api.ts`:

```typescript
import type { ChatRequest, ChatResponse } from './types';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

/**
 * Send a chat message to the AI assistant
 */
export async function sendChatMessage(
  userId: string,
  request: ChatRequest
): Promise<ChatResponse> {
  const token = getToken();
  if (!token) {
    throw new Error('Not authenticated');
  }

  const response = await fetch(`${API_URL}/api/${userId}/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`,
    },
    body: JSON.stringify(request),
  });

  if (response.status === 401) {
    // Clear token and redirect to login
    localStorage.removeItem('token');
    window.location.href = '/login';
    throw new Error('Session expired');
  }

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to send message');
  }

  return response.json();
}
```

## Error Handling Strategy

| HTTP Status | Frontend Action |
|-------------|-----------------|
| 200 | Display assistant response, update messages |
| 400 | Display validation error to user |
| 401 | Clear token, redirect to /login |
| 404 | Clear conversation_id, start new conversation |
| 503 | Display "Service unavailable" error with retry option |
| Network Error | Display "Connection failed" error |

## Request Timeout

Frontend should implement a 30-second timeout for chat requests:

```typescript
const controller = new AbortController();
const timeoutId = setTimeout(() => controller.abort(), 30000);

try {
  const response = await fetch(url, {
    ...options,
    signal: controller.signal,
  });
} finally {
  clearTimeout(timeoutId);
}
```

## Rate Limiting

The backend may implement rate limiting. Frontend should handle 429 responses:

```json
{
  "detail": "Too many requests. Please wait before sending another message."
}
```

Display the error message and disable the send button temporarily.
