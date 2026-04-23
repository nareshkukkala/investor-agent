# Investor AI Agent Dashboard — Design Spec

**Date:** 2026-04-23  
**Status:** Approved

---

## Overview

A full-stack web application where real estate investors log in and interact with 10 specialized AI agents. Each agent is powered by an existing `.md` skill file loaded as a Claude system prompt. The dashboard provides a chat interface for conversational agents and structured forms for data-heavy agents, with all sessions persisted to PostgreSQL.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React + Vite, React Router, TailwindCSS |
| Backend | FastAPI (Python), async, Pydantic |
| AI | Anthropic SDK — SSE streaming, `.md` files as system prompts |
| Auth | Google OAuth 2.0 via `authlib`, JWT session tokens |
| Database | PostgreSQL, SQLAlchemy ORM, Alembic migrations |

Monorepo structure:
```
/frontend    — React SPA
/backend     — FastAPI app
/skills      — 10 .md agent skill files (already exist)
```

---

## Authentication

- Google OAuth 2.0 sign-in flow
- Backend issues JWT on successful Google callback
- Frontend stores JWT in `httpOnly` cookie
- All API routes protected by auth middleware that verifies JWT

---

## Layout

**Persistent sidebar** (always visible) groups agents into 3 categories:
- **Sourcing**: Deal Sourcer, Market Analyst
- **Underwriting**: Financial Analyst, Feasibility Analyst, Deal Memo Writer
- **Portfolio & Ops**: Asset Manager, Strategy Ops, LP Communications, Acquisitions Coordinator, Tax/1031 Watchdog

**Agent Hub** (home screen) shows all 10 agents as a card grid with last-used timestamps and "Chat" / "Form" badges.

---

## Agent Interaction Types

### Chat Agents (7)
Conversational interface. Investor types or pastes input; agent responds with streaming text.

| Agent | Skill File |
|---|---|
| Deal Sourcer | `01-deal-sourcer.md` |
| Market Analyst | `04-market-analyst.md` |
| Deal Memo Writer | `05-deal-memo-writer.md` |
| Asset Manager | `06-asset-manager.md` |
| Strategy & Ops Lead | `07-strategy-ops-lead.md` |
| LP Communications | `08-lp-communications.md` |
| Acquisitions Coordinator | `09-acquisitions-coordinator.md` |

### Form Agents (3)
Structured input fields matching each agent's parameter schema. "Run Analysis" button submits to backend; output renders as a metrics panel.

| Agent | Skill File | Key Fields |
|---|---|---|
| Financial Analyst | `02-financial-analyst.md` | Purchase price, gross income, opex, vacancy, debt terms, hold period |
| Feasibility Analyst | `03-feasibility-analyst.md` | Address, intended use, asset class, proposed unit count |
| Tax / 1031 Watchdog | `10-tax-1031-watchdog.md` | Portfolio schedule, active 1031s, entity structure |

---

## API Design

### Auth
- `GET /auth/google` — redirect to Google OAuth
- `GET /auth/google/callback` — handle callback, issue JWT

### Chat (SSE streaming)
- `POST /chat/{agent_name}` — body: `{ conversation_id?, message }` → returns SSE stream
- `GET /conversations/{agent_name}` — list past conversations for this user + agent
- `GET /conversations/{conversation_id}/messages` — load a past conversation

### Forms
- `POST /analyze/{agent_name}` — body: structured form data → returns SSE stream
- `GET /form-results/{agent_name}` — list past form results for this user + agent

---

## Database Schema

```sql
users
  id UUID PK
  email TEXT UNIQUE
  name TEXT
  google_id TEXT UNIQUE
  avatar_url TEXT
  created_at TIMESTAMPTZ

conversations
  id UUID PK
  user_id UUID FK → users
  agent_name TEXT        -- e.g. "deal-sourcer"
  title TEXT             -- auto-generated from first message
  created_at TIMESTAMPTZ

messages
  id UUID PK
  conversation_id UUID FK → conversations
  role TEXT              -- "user" | "assistant"
  content TEXT
  created_at TIMESTAMPTZ

form_results
  id UUID PK
  user_id UUID FK → users
  agent_name TEXT
  input_data JSONB
  output_data JSONB      -- saved after stream completes
  created_at TIMESTAMPTZ
```

---

## Request Flow — Chat Agent

```
React (POST /chat/{agent})
  → FastAPI auth middleware (verify JWT)
  → Load .md skill file from /skills/
  → Build messages array (last 20 messages from conversation + new message)
  → Anthropic SDK stream (system = skill content, messages = history)
  → SSE response: yield tokens to React as they arrive
  → On stream complete: save full message to PostgreSQL
```

---

## Key UI States

- **Loading**: streaming indicator (animated dot) while Claude responds
- **History panel**: sidebar within each agent page listing past conversations / form runs, clickable to reload
- **New Chat**: resets conversation context, starts fresh session
- **Form output**: metrics grid (Cap Rate, CoC, DSCR, IRR) + recommendation banner (PROCEED / RENEGOTIATE / WALK)
- **Error state**: inline error message if Claude API call fails, with retry button

---

## Out of Scope (v1)

- Agent-to-agent pipeline (Deal Sourcer output auto-feeds Financial Analyst) — v2
- File upload (CSV/PDF drop for rent roll, T12) — v2
- Multi-user team accounts / role-based access — v2
- Claude Code CLI integration for batch automation — v2
