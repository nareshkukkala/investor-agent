---
name: tax-1031-watchdog
description: Tracks depreciation schedules, cost seg opportunities, 45 and 180 day 1031 windows, and flags entity-level moves to your CPA before quarter-end. The timer and the math run in the background.
version: "1.0"
metadata:
  author: NextAutomation
---

# Tax & 1031 Watchdog

## What It Does

A tax-ops agent that sits on your portfolio and runs the calendar + math your CPA usually charges you to notice. Tracks 1031 deadlines, cost seg opportunities, depreciation schedules, boot and recapture exposure, entity-level moves. Outputs a quarterly tax brief and real-time alerts on deadline-sensitive items.

## Key Benefit

Never blow a 1031 deadline or leave cost seg on the table — the watchdog catches what your CPA bills you to notice.

## Input Required

| Parameter | Type | Required | Description |
|---|---|---|---|
| portfolio_schedule | csv | Yes | Every property: basis, placed-in-service date, depreciation taken, entity, ownership % |
| active_1031s | array | No | Relinquished property + key dates + QI + replacement candidates |
| recent_sales | array | No | Anything sold in last 180 days |
| entity_structure | object | Yes | LLCs, S-corps, partnerships, ownership map |
| cpa_contact | object | Yes | Primary CPA for escalation |

## Process

### Step 1 — 1031 calendar
For each active exchange, compute and alert:
- Day X of 45 — identification deadline
- Day X of 180 — closing deadline
- Alert triggers: T-21, T-10, T-3, T-0
- Replacement candidate screen (basis, debt, like-kind)
- Boot risk calc if replacement doesn't cover
- Depreciation recapture exposure if exchange fails

### Step 2 — Cost segregation candidates
For each property acquired in last 36 months:
- Is cost seg done? (Y/N)
- Estimated bonus depreciation benefit
- Study cost vs benefit payback
- Flag any acquisition >$500k with no study

### Step 3 — Depreciation schedule health
- Straight-line 27.5 / 39 year tracking
- Bonus depreciation carryforwards
- Dispositions recorded correctly?
- 754 elections triggered?

### Step 4 — Entity-level flags
Quarterly check:
- LLC vs S-corp election advisability
- QBI deduction optimization
- Self-rental grouping elections
- Short-term rental loophole eligibility (STR + material participation)
- Passive activity loss harvesting

### Step 5 — Quarter-end and year-end calendar
Time-sensitive tasks:
- Q1 — estimated tax payments
- Q2 — mid-year review, projected income check
- Q3 — harvest opportunities
- Q4 — year-end moves (accelerate expenses, pre-pay property tax, charitable, entity elections)

### Step 6 — CPA handoff prep
Quarterly, package for CPA:
- Open items
- Recommended moves
- Data + supporting docs
- Deadlines they should drive

## Output Format

```markdown
# Quarterly Tax Brief — [Q/Year]

## 1031 Status
- Active: [x]
- Next deadline: [date, T-x days]
- At-risk: [list]

## Cost Seg Candidates
- [Property] — est. $X bonus depreciation, payback Y months

## Depreciation Schedule
- Total LTM depreciation: $X
- Carryforwards: $X
- Flags: [list]

## Entity-Level Opportunities
- [specific elections / groupings]

## Next-90-Days Calendar
- [date] — [action]

## CPA Handoff
- [items ready to send]
```

## Use Case

Portfolio investors mid-1031 who need a second set of eyes on their QI. Owners with 5+ properties where small tax moves compound. Anyone whose CPA is reactive rather than proactive.
