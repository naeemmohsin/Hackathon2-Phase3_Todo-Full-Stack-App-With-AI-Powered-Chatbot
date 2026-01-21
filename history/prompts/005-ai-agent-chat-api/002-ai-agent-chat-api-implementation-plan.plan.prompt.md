---
id: 002
title: AI Agent Chat API Implementation Plan
stage: plan
date: 2026-01-20
surface: agent
model: claude-opus-4-5-20251101
feature: 005-ai-agent-chat-api
branch: 005-ai-agent-chat-api
user: ACER
command: /sp.plan
labels: ["planning", "ai-agent", "chat-api", "openai-agents-sdk", "stateless", "mcp-tools"]
links:
  spec: specs/005-ai-agent-chat-api/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/005-ai-agent-chat-api/plan.md
  - specs/005-ai-agent-chat-api/research.md
  - specs/005-ai-agent-chat-api/data-model.md
  - specs/005-ai-agent-chat-api/quickstart.md
  - specs/005-ai-agent-chat-api/contracts/chat-api.yaml
tests:
  - N/A (planning phase)
---

## Prompt

/sp.plan Spec-5: AI Agent & Stateless Chat API

Planning objective:
- Implement a stateless chat API powered by OpenAI Agents SDK and MCP tools

Planning phases:
1. Data models
   - Define Conversation and Message SQLModel schemas
   - Link records to user_id

2. Chat endpoint
   - Implement POST /api/{user_id}/chat
   - Validate JWT and user ownership
   - Create or fetch conversation
   - Persist user message

3. Agent setup
   - Define agent instructions and behavior rules
   - Register MCP tools with agent
   - Configure agent runner

4. Request execution
   - Fetch conversation history from database
   - Build agent message context
   - Run agent and capture tool calls
   - Persist assistant response and tool metadata

5. Error handling
   - Handle invalid input
   - Handle tool execution failures
   - Return consistent error responses

Planning rules:
- No in-memory chat state
- MCP tools are the only mutation path
- Each request is self-contained
- Tasks must be atomic and Claude-executable

Plan completion criteria:
- Chat API works end-to-end
- AI invokes correct MCP tools
- Conversations resume after restart
- Stateless design is preserved

## Response snapshot

Created comprehensive implementation plan for Spec-5: AI Agent & Stateless Chat API.

**Research Completed** (Phase 0):
- OpenAI Agents SDK v0.6.7 integration patterns
- `@function_tool` decorator for tool registration
- `Runner.run()` with manual history reconstruction
- `RunResult.new_items` for tool call extraction

**Design Artifacts Created** (Phase 1):
1. `research.md` - SDK integration decisions and patterns
2. `data-model.md` - Conversation and Message SQLModel entities
3. `contracts/chat-api.yaml` - OpenAPI specification for POST /api/{user_id}/chat
4. `quickstart.md` - Setup and verification guide

**Implementation Plan** (8 Phases):
| Phase | Objective |
|-------|-----------|
| 1 | Dependencies and Environment |
| 2 | Data Models (Conversation, Message) |
| 3 | Chat Service (history reconstruction) |
| 4 | Agent Setup (tool wrappers) |
| 5 | Chat Endpoint (POST /api/{user_id}/chat) |
| 6 | Error Handling (400, 401, 404, 503) |
| 7 | Testing (pytest) |
| 8 | Integration Verification |

**Constitution Check**: All 6 principles verified:
- Spec-driven development ✅
- Zero manual coding ✅
- Stateless backend design ✅
- Tool-only AI actions ✅
- User isolation and security ✅
- Ordered specification execution ✅

## Outcome

- Impact: Complete implementation plan for AI agent chat API
- Tests: N/A (planning phase)
- Files: 5 artifacts created (plan.md, research.md, data-model.md, quickstart.md, contracts/chat-api.yaml)
- Next prompts: Proceed to /sp.tasks for task generation
- Reflection: Plan maintains stateless design by reconstructing history from DB per request

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Manual validation - PASS (all phases defined, dependencies mapped)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): N/A
