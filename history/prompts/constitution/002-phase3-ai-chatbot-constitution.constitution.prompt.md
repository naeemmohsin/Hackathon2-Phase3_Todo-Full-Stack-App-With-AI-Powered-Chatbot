---
id: 002
title: Phase-3 AI Chatbot Constitution
stage: constitution
date: 2026-01-20
surface: agent
model: claude-opus-4-5-20251101
feature: none
branch: main
user: ACER
command: /sp.constitution
labels: ["constitution", "phase-3", "ai-chatbot", "mcp-tools", "openai-agents"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - N/A
---

## Prompt

/sp.constitution

Project: Todo Full-Stack Web Application — Phase-3 (AI Chatbot Extension)

Scope:
- Continuation of Phase-2 (Spec-1 to Spec-3)
- Covers Spec-4 (MCP Tools), Spec-5 (AI Agent & Chat API), Spec-6 (Chat UI)

Core principles:
- Spec-driven, agentic workflow (spec → plan → tasks → Claude Code)
- Zero manual coding
- Stateless backend design
- Tool-only AI actions (via MCP)
- Security and user isolation preserved from Phase-2

Key standards:
- All task mutations occur only through MCP tools
- MCP tools are stateless and persist state to database
- AI agents must not access DB directly
- Conversation state is reconstructed per request
- Backend holds no in-memory chat or session state

Architecture constraints:
- Frontend: OpenAI ChatKit
- Backend: FastAPI
- AI: OpenAI Agents SDK
- MCP: Official MCP SDK
- ORM: SQLModel
- DB: Neon PostgreSQL
- Auth: Better Auth with JWT

Security requirements:
- All chat endpoints require valid JWT
- User identity derived from verified token
- MCP tools enforce user_id ownership
- Unauthorized access returns 401

Agent behavior rules:
- Natural language → explicit MCP tool calls
- Confirm all task mutations
- Handle errors gracefully
- No hallucinated task state

Development rules:
- Specs executed in order: Spec-4 → Spec-5 → Spec-6
- No implementation without spec and plan
- MCP tools before agent logic
- Agent logic before chat UI

Success criteria:
- Users manage todos via natural language
- AI uses MCP tools correctly
- Conversations persist across restarts
- Server remains stateless
- Phase-3 integrates cleanly with Phase-2

## Response snapshot

Updated the project constitution at `.specify/memory/constitution.md` to version 1.0.0 for Phase-3.

The constitution establishes 6 core principles tailored for AI Chatbot Extension:

1. **Spec-Driven Development**: All implementation follows spec → plan → tasks → Claude Code workflow
2. **Zero Manual Coding**: All code generated via Claude Code or agentic tools
3. **Stateless Backend Design**: No in-memory session state; all state persisted to database
4. **Tool-Only AI Actions**: Agents interact exclusively via MCP tools, no direct DB access
5. **User Isolation and Security**: JWT auth mandatory, user_id ownership enforced
6. **Ordered Specification Execution**: Spec-4 → Spec-5 → Spec-6 dependency order

Added sections for Architecture Constraints (fixed technology stack), Security Requirements (6 mandatory rules), Development Workflow (prohibited actions), and Governance procedures.

## Outcome

- ✅ Impact: Established Phase-3 governance for AI Chatbot Extension
- 🧪 Tests: N/A (constitution document, no tests)
- 📁 Files: 1 file updated (.specify/memory/constitution.md)
- 🔁 Next prompts: /sp.specify for Spec-4 (MCP Tools)
- 🧠 Reflection: Constitution captures stateless design and tool-only AI actions as critical architectural constraints

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Manual review - PASS (all placeholders filled, version/dates correct, no bracket tokens)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): N/A
