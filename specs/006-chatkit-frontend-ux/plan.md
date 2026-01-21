# Implementation Plan: ChatKit Frontend & Conversational UX

**Branch**: `006-chatkit-frontend-ux` | **Date**: 2026-01-20 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/006-chatkit-frontend-ux/spec.md`

## Summary

Build a chat-based UI for managing todos via natural language. The frontend integrates with the Spec-5 stateless chat API using React components (custom implementation instead of OpenAI ChatKit due to protocol incompatibility - see [research.md](./research.md)). Users send messages, receive AI assistant responses, and conversation state persists across page reloads via localStorage.

## Technical Context

**Language/Version**: TypeScript 5.x with React 18 (Next.js 14 App Router)
**Primary Dependencies**: Next.js, React, Tailwind CSS
**Storage**: localStorage (conversation_id only), API for message state
**Testing**: Manual testing (hackathon scope)
**Target Platform**: Web browser (Chrome, Firefox, Safari, Edge)
**Project Type**: Web application (frontend only - backend from Spec-5)
**Performance Goals**: Responsive UI, <30s API timeout
**Constraints**: Stateless frontend, REST API only, JWT auth required
**Scale/Scope**: Single user chat, single conversation at a time

## Constitution Check

*GATE: Constitution template not customized - using reasonable defaults*

| Gate | Status | Notes |
|------|--------|-------|
| Simplicity | PASS | Custom React components, no external chat libraries |
| Consistency | PASS | Follows existing codebase patterns (TaskList, CreateTaskForm) |
| Security | PASS | JWT auth, no secrets in frontend |
| Stateless | PASS | Only conversation_id in localStorage |

## Project Structure

### Documentation (this feature)

```text
specs/006-chatkit-frontend-ux/
├── plan.md              # This file
├── research.md          # OpenAI ChatKit evaluation + decision
├── data-model.md        # TypeScript types for chat
├── quickstart.md        # Development setup guide
├── contracts/
│   └── chat-api.md      # API contract documentation
├── checklists/
│   └── requirements.md  # Spec quality checklist
└── tasks.md             # Implementation tasks (created by /sp.tasks)
```

### Source Code (repository root)

```text
frontend/
├── src/
│   ├── app/
│   │   ├── chat/
│   │   │   └── page.tsx           # NEW: Chat page route
│   │   ├── dashboard/
│   │   │   └── page.tsx           # Existing: Add link to chat
│   │   └── ...
│   ├── components/
│   │   ├── chat/                  # NEW: Chat components
│   │   │   ├── ChatContainer.tsx  # Main chat layout
│   │   │   ├── MessageList.tsx    # Scrollable messages
│   │   │   ├── MessageItem.tsx    # Single message display
│   │   │   ├── ChatInput.tsx      # Message input form
│   │   │   └── EmptyState.tsx     # Empty conversation
│   │   ├── tasks/                 # Existing task components
│   │   └── ui/                    # Existing UI components
│   └── lib/
│       ├── types.ts               # EXTEND: Add chat types
│       └── api.ts                 # EXTEND: Add sendChatMessage
└── ...
```

**Structure Decision**: Web application structure (Option 2). This feature adds to the existing `frontend/` directory, creating new `chat/` component folder and extending existing `lib/` files. No backend changes required (Spec-5 provides the API).

## Implementation Phases

### Phase 1: Types & API Client

1. Add chat types to `frontend/src/lib/types.ts`
2. Add `sendChatMessage()` function to `frontend/src/lib/api.ts`
3. Add localStorage helpers for conversation_id

### Phase 2: Chat Components

Build components bottom-up (dependencies first):

1. **EmptyState** - No dependencies
2. **MessageItem** - Renders single message (user/assistant differentiation)
3. **MessageList** - Contains MessageItem list, handles scroll
4. **ChatInput** - Form with input + send button
5. **ChatContainer** - Orchestrates all components, manages state

### Phase 3: Chat Page & Navigation

1. Create `/app/chat/page.tsx` with auth protection
2. Add "Chat" link to dashboard header
3. Implement conversation persistence (localStorage)

### Phase 4: Error Handling & Polish

1. Loading states (sending indicator, typing indicator)
2. Error display (inline errors, toast notifications)
3. Auto-scroll to latest message
4. Input disable during send
5. Session expiry handling (401 → redirect)

## Component Specifications

### ChatContainer (Main Orchestrator)

```typescript
// State
const [messages, setMessages] = useState<Message[]>([]);
const [conversationId, setConversationId] = useState<string | null>(null);
const [isLoading, setIsLoading] = useState(false);
const [error, setError] = useState<string | null>(null);

// Lifecycle
useEffect(() => {
  // Load conversation_id from localStorage on mount
  const savedId = localStorage.getItem('chat_conversation_id');
  if (savedId) setConversationId(savedId);
}, []);

// Handlers
const handleSendMessage = async (content: string) => {
  // 1. Add optimistic user message
  // 2. Call API
  // 3. Add assistant response
  // 4. Save conversation_id to localStorage
};

const handleNewConversation = () => {
  setMessages([]);
  setConversationId(null);
  localStorage.removeItem('chat_conversation_id');
};
```

### MessageItem (Visual Differentiation)

| Property | User Message | Assistant Message |
|----------|--------------|-------------------|
| Alignment | Right | Left |
| Background | Blue (primary) | Gray (neutral) |
| Avatar/Icon | User initial | Bot icon |
| Tool calls | Hidden | Displayed (collapsible) |

### ChatInput (Form)

- Text input with placeholder "Type a message..."
- Send button (disabled when empty or loading)
- Enter key submits (Shift+Enter for newline if multiline)
- Auto-focus on mount

## Risk Mitigations

| Risk | Mitigation |
|------|------------|
| API timeout | 30s timeout with abort controller, error message |
| Lost messages on refresh | Conversation_id persists; messages fetched from context |
| Concurrent sends | Disable input while sending |
| Session expiry | Catch 401, clear token, redirect to login |

## Acceptance Criteria

- [ ] Chat page accessible at `/chat` route
- [ ] Authenticated users can send messages
- [ ] User messages appear immediately (optimistic)
- [ ] Assistant responses display after API call
- [ ] Messages visually differentiated (user vs assistant)
- [ ] Conversation persists across page refresh
- [ ] Loading indicator during API call
- [ ] Error messages display for failures
- [ ] 401 errors redirect to login
- [ ] "New Conversation" clears chat and localStorage
- [ ] Mobile responsive (320px+)

## Dependencies

- **Spec-5**: AI Agent & Stateless Chat API (must be running)
- **Phase-2 Auth**: Better Auth + JWT (existing implementation)
- **Existing UI**: Button, Input components from `components/ui/`

## Next Steps

Run `/sp.tasks` to generate atomic implementation tasks from this plan.
