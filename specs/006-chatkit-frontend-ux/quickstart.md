# Quickstart: ChatKit Frontend & Conversational UX

**Feature Branch**: `006-chatkit-frontend-ux`
**Created**: 2026-01-20

## Prerequisites

- Node.js 18+ installed
- Backend running (Spec-5 chat API at http://localhost:8000)
- User account created and authenticated

## Development Setup

### 1. Ensure Backend is Running

```bash
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

Verify the chat endpoint is available:
```bash
curl -X POST http://localhost:8000/api/{user_id}/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer {token}" \
  -d '{"message": "Hello"}'
```

### 2. Start Frontend Development Server

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at http://localhost:3000

### 3. Environment Variables

Ensure `frontend/.env.local` contains:
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## File Structure

New files to create for this feature:

```
frontend/src/
├── app/
│   └── chat/
│       └── page.tsx              # Chat page route
├── components/
│   └── chat/
│       ├── ChatContainer.tsx     # Main chat layout
│       ├── MessageList.tsx       # Message display area
│       ├── MessageItem.tsx       # Single message component
│       ├── ChatInput.tsx         # Message input form
│       └── EmptyState.tsx        # Empty conversation view
└── lib/
    └── types.ts                  # Add chat types (extend existing)
    └── api.ts                    # Add chat API function (extend existing)
```

## Implementation Order

1. **Types** - Add chat types to `lib/types.ts`
2. **API** - Add `sendChatMessage` to `lib/api.ts`
3. **EmptyState** - Simple component, no dependencies
4. **MessageItem** - Single message rendering
5. **MessageList** - Scrollable message container
6. **ChatInput** - Message input form
7. **ChatContainer** - Assembles all chat components
8. **Chat Page** - Route at `/chat` with auth protection

## Testing Checklist

### Manual Testing Steps

1. **Authentication**
   - [ ] Navigate to /chat without login → redirected to /login
   - [ ] Login and navigate to /chat → chat page loads

2. **Send Message**
   - [ ] Type message and click Send → message appears
   - [ ] Press Enter to send → message sends
   - [ ] Loading indicator shows while waiting
   - [ ] Assistant response appears

3. **Conversation Persistence**
   - [ ] Send message → refresh page → conversation_id persists
   - [ ] Continue conversation → context is maintained

4. **Error Handling**
   - [ ] Disable network → error message shown
   - [ ] Empty message → send button disabled
   - [ ] Invalid conversation_id → new conversation starts

5. **UI States**
   - [ ] Empty state shows for new conversation
   - [ ] Messages scroll to bottom on new message
   - [ ] Input disabled while sending

## Common Issues

### API Connection Failed
- Check backend is running on port 8000
- Verify `NEXT_PUBLIC_API_URL` in `.env.local`
- Check CORS is enabled on backend

### 401 Unauthorized
- JWT token expired → re-login
- Token not in localStorage → authentication issue

### Messages Not Persisting
- Check localStorage `chat_conversation_id`
- Verify conversation_id in API response

## Related Documentation

- [Spec-5: AI Agent & Chat API](../../specs/005-ai-agent-chat-api/spec.md)
- [Spec-6: ChatKit Frontend](./spec.md)
- [Data Model](./data-model.md)
- [API Contract](./contracts/chat-api.md)
