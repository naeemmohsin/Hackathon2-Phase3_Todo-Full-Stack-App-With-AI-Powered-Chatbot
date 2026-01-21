# Research: ChatKit Frontend & Conversational UX

**Feature Branch**: `006-chatkit-frontend-ux`
**Research Date**: 2026-01-20
**Status**: Complete

## Research Questions

### 1. OpenAI ChatKit Compatibility with Custom Backend

**Question**: Can OpenAI ChatKit integrate with the existing Spec-5 REST API (POST /api/{user_id}/chat)?

**Finding**: **NO - Protocol Mismatch**

ChatKit requires one of two backend configurations:
1. **OpenAI-Hosted Backend** (Agent Builder): Uses client secrets and OpenAI's hosted infrastructure
2. **Self-Hosted Backend**: Requires implementing the ChatKit protocol via the ChatKit Python SDK

The existing Spec-5 API uses a custom REST contract:
```json
// Request
{ "message": "...", "conversation_id": "optional-uuid" }

// Response
{ "conversation_id": "uuid", "response": "...", "tool_calls": [...] }
```

This contract does **not** match ChatKit's expected protocol.

**Sources**:
- [ChatKit Documentation](https://platform.openai.com/docs/guides/chatkit)
- [GitHub - openai/chatkit-js](https://github.com/openai/chatkit-js)
- [@openai/chatkit-react - npm](https://www.npmjs.com/package/@openai/chatkit-react)

### 2. Integration Options Evaluated

| Option | Description | Pros | Cons |
|--------|-------------|------|------|
| A. ChatKit + Backend Adaptation | Modify Spec-5 API to implement ChatKit protocol | Use ChatKit's full feature set | Significant backend changes, delays timeline |
| B. Custom React Chat UI | Build chat components using existing patterns | Works with current API, faster, full control | No ChatKit branding/features |
| C. ChatKit with Custom Fetch | Try to intercept ChatKit requests to custom API | Minimal backend changes | Uncertain compatibility, may not work |

**Decision**: **Option B - Custom React Chat UI**

**Rationale**:
1. **Hackathon Timeline**: Custom UI is faster to implement than protocol adaptation
2. **Existing Patterns**: Project already has React components (TaskList, CreateTaskForm) with Tailwind CSS
3. **API Compatibility**: Works directly with Spec-5 API without modification
4. **Control**: Full control over UX, error handling, and state management
5. **Risk Mitigation**: No dependency on external protocol compliance

**Alternative Rejected**: ChatKit integration would require either:
- Rewriting Spec-5 to use ChatKit Python SDK (backend redesign)
- Implementing ChatKit protocol adapter (additional complexity)
Both options add risk and delay to a hackathon project.

### 3. Chat UI Component Architecture

**Question**: What component structure best fits the existing codebase?

**Finding**: Follow existing patterns from `frontend/src/components/`

```
frontend/src/components/chat/
├── ChatPage.tsx          # Main chat page (follows dashboard/page.tsx pattern)
├── ChatContainer.tsx     # Chat layout with header + messages + input
├── MessageList.tsx       # Scrollable message container (similar to TaskList)
├── MessageItem.tsx       # Individual message display (similar to TaskItem)
├── ChatInput.tsx         # Message input form (similar to CreateTaskForm)
└── EmptyState.tsx        # Empty conversation state (similar to empty task list)
```

### 4. State Management Approach

**Question**: How should chat state be managed?

**Finding**: Use React useState + useEffect, consistent with dashboard page

- **Messages**: Local state, fetched from API conversation history
- **conversation_id**: localStorage for persistence across reloads
- **Loading/Error states**: Local state with conditional rendering
- **No global state**: Keep it simple, no Redux/Zustand needed

### 5. API Integration Pattern

**Question**: How to integrate with the chat API?

**Finding**: Follow existing `frontend/src/lib/api.ts` patterns

```typescript
// Add to api.ts
export async function sendChatMessage(
  userId: string,
  message: string,
  conversationId?: string
): Promise<ChatResponse>

export async function getConversationHistory(
  userId: string,
  conversationId: string
): Promise<Message[]>
```

Note: Spec-5 API doesn't have a separate history endpoint. History is implicit in agent context. Frontend will accumulate messages in local state and persist conversation_id only.

### 6. Authentication Flow

**Question**: How does auth work with the chat endpoint?

**Finding**: Reuse existing Better Auth pattern

- JWT token already in localStorage (`getToken()` from `api.ts`)
- All API calls include `Authorization: Bearer {token}` header
- 401 responses redirect to `/login` (existing pattern in dashboard)
- user_id extracted from JWT for API path parameter

## Technology Decisions Summary

| Area | Decision | Rationale |
|------|----------|-----------|
| UI Framework | React + Tailwind CSS (existing) | Consistency with codebase |
| Chat Library | Custom components (not ChatKit) | API protocol incompatibility |
| State Management | React useState/useEffect | Simple, matches existing pages |
| API Client | Extend existing api.ts | Consistent patterns, shared auth |
| Persistence | localStorage (conversation_id only) | Stateless frontend per spec |

## Risks and Mitigations

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| UI styling inconsistency | Low | Medium | Use existing UI components (Button, Input) |
| Message history desync | Medium | Medium | Clear state on conversation_id change |
| Slow API responses | Medium | Low | Loading indicators, timeout handling |

## Next Steps

1. Create data-model.md with Message/Conversation types
2. Create API contract extension in contracts/
3. Implement chat components following existing patterns
4. Write quickstart.md for development setup
