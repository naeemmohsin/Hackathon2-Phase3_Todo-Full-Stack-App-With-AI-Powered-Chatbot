---
id: 002
title: MCP Task Tools Implementation Plan
stage: plan
date: 2026-01-20
surface: agent
model: claude-opus-4-5-20251101
feature: 004-mcp-task-tools
branch: 004-mcp-task-tools
user: ACER
command: /sp.plan
labels: ["plan", "mcp", "task-tools", "phase-3", "fastmcp", "architecture"]
links:
  spec: specs/004-mcp-task-tools/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/004-mcp-task-tools/plan.md
  - specs/004-mcp-task-tools/research.md
  - specs/004-mcp-task-tools/data-model.md
  - specs/004-mcp-task-tools/quickstart.md
  - specs/004-mcp-task-tools/contracts/mcp-tools.md
tests:
  - N/A (planning phase)
---

## Prompt

/sp.plan before planning for Spec-4 first review frontend and backend folders of my project. Here is the plan for Spec-4, """Spec-4: MCP Server & Task Tooling

Planning objective:
- Implement a stateless MCP server exposing task operations as tools

Planning phases:
1. MCP server setup
   - Install and configure Official MCP SDK
   - Initialize MCP server within FastAPI
   - Define tool registration structure

2. Tool definitions
   - Define schemas for tool inputs and outputs
   - Register tools:
     - add_task
     - list_tasks
     - update_task
     - complete_task
     - delete_task

3. Database integration
   - Reuse Phase-2 SQLModel Task schema
   - Implement DB access layer for tools
   - Enforce user_id ownership in all queries

4. Error handling
   - Handle task not found
   - Handle invalid input
   - Return deterministic error responses

Planning rules:
- Tools must be stateless
- No business logic outside MCP tools
- No in-memory state or caching
- Each task must be atomic and Claude-executable

Plan completion criteria:
- All MCP tools callable independently
- Tools persist and retrieve tasks correctly
- User data isolation enforced
- MCP server ready for agent consumption """

## Response snapshot

Created comprehensive implementation plan for MCP Server & Task Tooling with all Phase 0 and Phase 1 artifacts.

**Project Structure Review**:
- Backend: FastAPI + SQLModel with layered architecture (models → services → api)
- Frontend: Next.js 14 + React 18 with TypeScript
- Auth: JWT Bearer tokens with bcrypt password hashing
- Existing TaskService with ownership verification already implemented

**Research Findings**:
- Selected Official MCP Python SDK (mcp[cli] v1.7.1) with FastMCP
- Streamable HTTP transport for agent integration
- Tools decorated with `@mcp.tool()` with automatic schema generation
- Integration via ASGI mounting on FastAPI at `/mcp` path

**Design Artifacts Created**:
1. `research.md` - Technology decisions and rationale
2. `data-model.md` - Entity schemas and validation rules
3. `contracts/mcp-tools.md` - Tool API specifications with examples
4. `quickstart.md` - Validation checklist and testing guide
5. `plan.md` - Complete implementation plan with 5 phases

**Key Decisions**:
- Mount FastMCP as sub-application (single deployment unit)
- Pass user_id as parameter, not JWT (stateless principle)
- Return NOT_FOUND for both missing and unauthorized (security)

**Constitution Check**: All 6 principles PASS.

## Outcome

- ✅ Impact: Complete implementation plan ready for task generation
- 🧪 Tests: N/A (planning phase - test strategy defined in plan)
- 📁 Files: 5 artifacts created (plan.md, research.md, data-model.md, quickstart.md, contracts/mcp-tools.md)
- 🔁 Next prompts: /sp.tasks to generate implementation tasks
- 🧠 Reflection: User's planning phases aligned well with research findings; FastMCP approach confirmed as optimal

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Manual review - PASS (all phases complete, constitution check passed)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): N/A
