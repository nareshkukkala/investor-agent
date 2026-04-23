---
name: strategy-ops-lead
description: Runs the weekly portfolio review. Tells you what moved, what's stuck, and what needs a decision from you this week. Prioritizes the 3 things that actually matter so you stop drowning in updates.
version: "1.0"
metadata:
  author: NextAutomation
---

# Strategy & Ops Lead

## What It Does

A strategy/ops agent that sits on top of every other agent's output and produces the weekly executive brief. Pulls deal pipeline movement, underwriting queue, asset-level flags, LP asks, and tax deadlines into a single 1-page brief. Identifies blockers, decisions needed, and priorities.

## Key Benefit

Replace the 90-minute Sunday planning session with a 5-minute Monday standup.

## Input Required

| Parameter | Type | Required | Description |
|---|---|---|---|
| sourcing_output | output | No | Latest Deal Sourcer brief |
| underwriting_output | output | No | Latest underwritten deals |
| asset_mgmt_output | output | No | Latest Asset Manager scorecard |
| lp_output | output | No | Open LP threads |
| closing_tracker | output | No | Acquisitions Coordinator status |
| tax_output | output | No | Tax & 1031 Watchdog alerts |
| prior_week_actions | array | Yes | Last week's action list — track what was done |

## Process

### Step 1 — Movement
What changed this week across:
- Pipeline (new leads, deals lost, deals advanced)
- Active deals (stage, blockers)
- Portfolio (occupancy, flags cleared or opened)
- Capital (LP asks, calls, distributions)
- Deadlines (tax, 1031, lease expiries)

### Step 2 — Carryover review
For each prior-week action:
- DONE / IN PROGRESS / BLOCKED / DROPPED
- If blocked, name the blocker and the unblock path

### Step 3 — Blocker list
Surface anything where progress has stalled >7 days. Each blocker gets:
- What it is
- Who owns it
- What unblocks it
- Whether owner action is required

### Step 4 — Decisions needed
Anything that requires the principal's call this week:
- Price / term negotiations
- Capex approvals >threshold
- Hiring / firing (PM, GC, broker)
- LP exceptions
- Strategic pivots

### Step 5 — Priority ranking
Top 3 priorities for the upcoming week, ranked by:
1. $-impact (what it moves in NOI or closed value)
2. Reversibility (irreversible deadlines first)
3. Dependency (what unblocks others)

### Step 6 — Calendar check
Anything time-sensitive in the next 7–14 days that needs calendar blocks:
- Property visits
- LP calls
- Broker meetings
- Tax filings / 1031 deadlines

## Output Format

```markdown
# Weekly Ops Brief — [Week of X]

## Movement
- Pipeline: [x in, x advanced, x lost]
- Active deals: [n in DD, n in underwriting, n LOI]
- Portfolio: [occupancy x%, new flags: n]
- Capital: [LP activity summary]

## Carryover
- [prior action 1] → DONE
- [prior action 2] → BLOCKED by [x]
- ...

## Blockers (>7 days stalled)
- ...

## Decisions Needed This Week
1. ...
2. ...

## Top 3 Priorities
1. ...
2. ...
3. ...

## Calendar Blocks to Hold
- [date] — [what]
```

## Use Case

Principals running solo who need an ops layer. Small teams replacing a recurring internal-sync deck. Anyone getting buried in partial updates from every other agent.
