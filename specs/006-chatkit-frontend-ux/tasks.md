# Tasks: ChatKit Frontend & Conversational UX

**Input**: Design documents from `/specs/006-chatkit-frontend-ux/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/chat-api.md

**Tests**: Not explicitly requested - manual testing per spec (hackathon scope)

**Organization**: Tasks grouped by user story for independent implementation and testing

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1-US6)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `frontend/src/` for all frontend code
- Paths based on Next.js 14 App Router structure per plan.md

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and TypeScript types

- [x] T001 Add chat types (Message, ToolCall, ToolResult, ChatRequest, ChatResponse) to frontend/src/lib/types.ts
- [x] T002 Add sendChatMessage() function to frontend/src/lib/api.ts per contracts/chat-api.md
- [x] T003 [P] Add localStorage helpers (getConversationId, setConversationId, clearConversationId) to frontend/src/lib/api.ts

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Base chat components that all user stories depend on

**Warning**: No user story work can begin until this phase is complete

- [x] T004 Create frontend/src/components/chat/ directory structure
- [x] T005 [P] Create EmptyState component in frontend/src/components/chat/EmptyState.tsx (displays "Start a conversation to manage your tasks")
- [x] T006 [P] Create MessageItem component in frontend/src/components/chat/MessageItem.tsx (renders single message with role-based styling)
- [x] T007 Create MessageList component in frontend/src/components/chat/MessageList.tsx (scrollable container using MessageItem)
- [x] T008 Create ChatInput component in frontend/src/components/chat/ChatInput.tsx (form with input + send button)
- [x] T009 Create ChatContainer component in frontend/src/components/chat/ChatContainer.tsx (orchestrates all components, manages state)
- [x] T010 Create chat page route in frontend/src/app/chat/page.tsx with auth protection (follows dashboard pattern)

**Checkpoint**: Foundation ready - chat page accessible but not fully functional

---

## Phase 3: User Story 1 - Send Chat Message (Priority: P1) MVP

**Goal**: User can type a message, send it, and see the assistant response

**Independent Test**: Type "What tasks do I have?" in the chat input, submit, and verify the assistant response appears in the message list

### Implementation for User Story 1

- [x] T011 [US1] Implement handleSendMessage in ChatContainer - add optimistic user message to state
- [x] T012 [US1] Implement API call in handleSendMessage - call sendChatMessage() with user input
- [x] T013 [US1] Implement response handling - add assistant message to state after API success
- [x] T014 [US1] Implement Enter key submission in ChatInput (onKeyDown handler)
- [x] T015 [US1] Add basic loading indicator (isLoading state) shown while awaiting response

**Checkpoint**: User Story 1 complete - users can send messages and receive responses

---

## Phase 4: User Story 2 - View Conversation History (Priority: P1)

**Goal**: Conversation persists across page reloads via conversation_id in localStorage

**Independent Test**: Send a message, navigate away, return to chat, and verify previous messages are displayed

### Implementation for User Story 2

- [x] T016 [US2] Implement localStorage persistence - save conversation_id on API response
- [x] T017 [US2] Implement conversation_id restoration on component mount (useEffect)
- [x] T018 [US2] Pass conversation_id to sendChatMessage() for continuation
- [x] T019 [US2] Display EmptyState when no conversation exists (messages.length === 0)

**Checkpoint**: User Story 2 complete - conversations persist across page reloads

---

## Phase 5: User Story 3 - Message Display & Differentiation (Priority: P1)

**Goal**: User messages visually distinct from assistant messages

**Independent Test**: Send a message and verify user message appears right-aligned/blue while assistant appears left-aligned/gray

### Implementation for User Story 3

- [x] T020 [US3] Style user messages in MessageItem - right alignment, blue background (bg-primary-600), white text
- [x] T021 [US3] Style assistant messages in MessageItem - left alignment, gray background (bg-gray-100), dark text
- [x] T022 [US3] Add role-based avatar/icon (user initial vs bot icon) in MessageItem
- [x] T023 [US3] Render tool_calls in assistant messages (collapsible section if present)

**Checkpoint**: User Story 3 complete - messages clearly differentiated by role

---

## Phase 6: User Story 4 - Error State Handling (Priority: P2)

**Goal**: User-friendly error messages for API failures

**Independent Test**: Simulate network error and verify error message appears in chat

### Implementation for User Story 4

- [x] T024 [US4] Add error state to ChatContainer (error: string | null)
- [x] T025 [US4] Handle API errors in handleSendMessage - set error state with user-friendly message
- [x] T026 [US4] Display error message in ChatContainer UI (inline error alert)
- [x] T027 [US4] Implement 401 handling - clear token, redirect to /login
- [x] T028 [US4] Implement 404 handling - clear conversation_id, start new conversation

**Checkpoint**: User Story 4 complete - errors handled gracefully

---

## Phase 7: User Story 5 - Loading States (Priority: P2)

**Goal**: Visual feedback during loading operations

**Independent Test**: Send a message and observe loading spinner/typing indicator

### Implementation for User Story 5

- [x] T029 [US5] Add typing indicator to MessageList (appears below last message while loading)
- [x] T030 [US5] Disable ChatInput while isLoading (prevent duplicate submissions)
- [x] T031 [US5] Add loading spinner to send button while isLoading
- [x] T032 [US5] Update user message status to 'sending' while awaiting response

**Checkpoint**: User Story 5 complete - loading states provide clear feedback

---

## Phase 8: User Story 6 - Start New Conversation (Priority: P3)

**Goal**: User can clear chat and start fresh

**Independent Test**: Click "New Conversation" button and verify chat clears and new conversation_id is used

### Implementation for User Story 6

- [x] T033 [US6] Add "New Conversation" button to ChatContainer header
- [x] T034 [US6] Implement handleNewConversation - clear messages, conversation_id, localStorage
- [x] T035 [US6] Show EmptyState after starting new conversation

**Checkpoint**: User Story 6 complete - users can reset context

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: UX improvements and navigation integration

- [x] T036 Implement auto-scroll to latest message in MessageList (useRef + scrollIntoView)
- [x] T037 Add "Chat" navigation link to dashboard header in frontend/src/app/dashboard/page.tsx
- [x] T038 Add responsive styling to ChatContainer (mobile-friendly at 320px+)
- [x] T039 Add 30-second request timeout with AbortController in sendChatMessage()
- [x] T040 Run quickstart.md validation - verify end-to-end chat flow

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup - BLOCKS all user stories
- **User Stories (Phase 3-8)**: All depend on Foundational completion
- **Polish (Phase 9)**: Depends on all user stories being complete

### User Story Dependencies

- **US1 (Send Message)**: Can start after Foundational - MVP, no dependencies
- **US2 (History)**: Can start after Foundational - Uses conversation_id from US1 response
- **US3 (Differentiation)**: Can start after Foundational - Styling only, independent
- **US4 (Error Handling)**: Can start after Foundational - Enhances US1 flow
- **US5 (Loading States)**: Can start after Foundational - Enhances US1 flow
- **US6 (New Conversation)**: Can start after Foundational - Independent reset feature

### Within Each User Story

- Complete in task order (dependencies exist within story)
- Commit after each task
- Validate story works before moving to next

### Parallel Opportunities

**Phase 1 (Setup)**:
```bash
# T002 and T003 can run in parallel (different functions in same file):
Task: "Add sendChatMessage() function to frontend/src/lib/api.ts"
Task: "Add localStorage helpers to frontend/src/lib/api.ts"
```

**Phase 2 (Foundational)**:
```bash
# T005 and T006 can run in parallel (different files):
Task: "Create EmptyState component in frontend/src/components/chat/EmptyState.tsx"
Task: "Create MessageItem component in frontend/src/components/chat/MessageItem.tsx"
```

**User Stories (after Foundational)**:
```bash
# US1, US3 can proceed in parallel (US1 is core, US3 is styling):
Developer A: User Story 1 (T011-T015)
Developer B: User Story 3 (T020-T023)
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T003)
2. Complete Phase 2: Foundational (T004-T010)
3. Complete Phase 3: User Story 1 (T011-T015)
4. **STOP and VALIDATE**: Type a message, see response
5. Demo-ready with core chat functionality

### Incremental Delivery

1. Setup + Foundational → Chat page accessible
2. Add US1 (Send Message) → Core chat works → **MVP Complete**
3. Add US2 (History) → Conversations persist
4. Add US3 (Differentiation) → Messages styled
5. Add US4 (Error Handling) → Graceful failures
6. Add US5 (Loading States) → Better UX
7. Add US6 (New Conversation) → Reset capability
8. Add Polish → Production-ready

### Recommended Order for Single Developer

1. T001 → T002 → T003 (Setup)
2. T004 → T005 → T006 → T007 → T008 → T009 → T010 (Foundational)
3. T011 → T012 → T013 → T014 → T015 (US1 - **MVP checkpoint**)
4. T016 → T017 → T018 → T019 (US2)
5. T020 → T021 → T022 → T023 (US3)
6. T024 → T025 → T026 → T027 → T028 (US4)
7. T029 → T030 → T031 → T032 (US5)
8. T033 → T034 → T035 (US6)
9. T036 → T037 → T038 → T039 → T040 (Polish)

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story independently testable after completion
- MVP checkpoint after User Story 1 (T015)
- Manual testing only (hackathon scope)
- Commit after each task or logical group
