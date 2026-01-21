---
id: "0002"
title: "ChatKit Frontend Implementation Plan"
stage: plan
date: 2026-01-20
surface: agent
model: claude-opus-4-5-20251101
feature: 006-chatkit-frontend-ux
branch: 006-chatkit-frontend-ux
user: ACER
command: /sp.plan
labels: ["chatkit", "frontend", "planning", "react", "chat-ui"]
links:
  spec: specs/006-chatkit-frontend-ux/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/006-chatkit-frontend-ux/plan.md
  - specs/006-chatkit-frontend-ux/research.md
  - specs/006-chatkit-frontend-ux/data-model.md
  - specs/006-chatkit-frontend-ux/quickstart.md
  - specs/006-chatkit-frontend-ux/contracts/chat-api.md
tests:
  - N/A (planning phase)
---

## Prompt

Spec-6: ChatKit Frontend & Conversational UX

Planning objective:
- Implement a chat-based UI using ChatKit integrated with the stateless chat API

Planning phases:
1. Frontend setup
   - Integrate OpenAI ChatKit
   - Configure environment variables
   - Reuse Phase-2 auth setup

2. Chat UI
   - Build chat screen layout
   - Render user and assistant messages
   - Handle message input and submission

3. API integration
   - Call POST /api/{user_id}/chat
   - Attach JWT to requests
   - Pass and persist conversation_id

4. State handling
   - Load conversation on refresh
   - Handle loading, empty, and error states
   - Prevent duplicate submissions

5. UX polish
   - Auto-scroll on new messages
   - Disable input while processing
   - Show friendly confirmations

Planning rules:
- UI holds no business state
- Backend is source of truth
- Auth must be validated before chat access
- Tasks must be atomic and Claude-executable

Plan completion criteria:
- Chat UI works end-to-end
- Conversations resume after reload
- Errors handled gracefully
- UX is demo-ready

## Response snapshot

Created implementation plan for ChatKit Frontend with key architectural decision:

**Decision: Custom React Chat UI instead of OpenAI ChatKit**

Research found that OpenAI ChatKit requires protocol compliance (either hosted Agent Builder or ChatKit Python SDK backend). The existing Spec-5 API uses a custom REST contract that doesn't match ChatKit's protocol. Building custom React components is faster and works directly with the existing API.

**Artifacts Created:**
- `plan.md` - 4-phase implementation plan
- `research.md` - ChatKit evaluation + decision rationale
- `data-model.md` - TypeScript types (Message, ChatRequest, ChatResponse)
- `quickstart.md` - Development setup guide
- `contracts/chat-api.md` - API integration contract

**Implementation Phases:**
1. Types & API Client (extend existing lib/)
2. Chat Components (5 new components in components/chat/)
3. Chat Page & Navigation (/chat route + dashboard link)
4. Error Handling & Polish (loading states, auto-scroll, 401 handling)

## Outcome

- ✅ Impact: Complete implementation plan ready for task generation
- 🧪 Tests: N/A (planning phase - no code written)
- 📁 Files: 5 files created (plan.md, research.md, data-model.md, quickstart.md, contracts/chat-api.md)
- 🔁 Next prompts: `/sp.tasks` to generate atomic implementation tasks
- 🧠 Reflection: ChatKit protocol incompatibility discovered early, preventing integration issues later

## Evaluation notes (flywheel)

- Failure modes observed: None - research identified ChatKit protocol mismatch before implementation
- Graders run and results (PASS/FAIL): Constitution check PASS (all gates passed)
- Prompt variant (if applicable): Standard /sp.plan flow with research phase
- Next experiment (smallest change to try): N/A - proceed to task generation
