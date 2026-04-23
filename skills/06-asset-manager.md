---
name: asset-manager
description: Watches KPIs across every property you own — occupancy, collections, expense variance, capex pacing — and flags anomalies before the property manager emails you about them. Builds the weekly portfolio scorecard.
version: "1.0"
metadata:
  author: NextAutomation
---

# Asset Manager

## What It Does

A portfolio-level asset manager that ingests monthly P&L, rent roll, and work-order feed across every property you own. Builds a weekly scorecard, flags anomalies, and surfaces the 3 actions that will move NOI most this month. Compares actual rents to market and flags below-market units before renewal.

## Key Benefit

Catch underperformers before they eat a quarter of NOI. Monthly discipline beats quarterly surprise.

## Input Required

| Parameter | Type | Required | Description |
|---|---|---|---|
| rent_roll | file/csv | Yes | Current rent roll across all properties |
| t12_pnl | file/csv | Yes | Trailing 12 P&L per property |
| budget | file/csv | No | Annual budget — enables variance analysis |
| capex_plan | file/csv | No | Approved capex schedule |
| market_rent_feed | source | No | Zillow/RealPage pull or manual input |

## Process

### Step 1 — Aggregate
Normalize inputs per property:
- Units, occupied, vacant, notice
- GSI, effective income, opex, NOI
- Capex YTD vs budget
- Delinquency (0–30, 31–60, 61+)

### Step 2 — KPI scorecard per property

| KPI | Target | Actual | Flag |
|---|---|---|---|
| Physical occupancy | ≥95% | x% | [Y/N] |
| Economic occupancy | ≥92% | x% | [Y/N] |
| Collections | ≥98% | x% | [Y/N] |
| Expense ratio | ≤45% | x% | [Y/N] |
| Capex pacing | on schedule | x% | [Y/N] |
| DSCR | ≥1.25 | x | [Y/N] |

### Step 3 — Portfolio roll-up
- Total units / total occupied
- Weighted avg occupancy
- Total NOI MoM and YoY
- Delinquency aging buckets
- Top 3 underperformers by $-variance

### Step 4 — Anomaly detection
Flag any property with:
- >5% drop in collections MoM
- Expense line >20% over budget
- Vacancy > 2 units sudden
- Capex >120% of approved
- Below-market rent gap >$150/unit

### Step 5 — Renewal calendar
Next 90 days:
- Lease expiries
- Actual rent vs market
- Recommended renewal terms per unit

### Step 6 — Action list
Top 3 owner actions this week, ranked by $ impact:
- [e.g., "Raise rent on Unit 4B to $1,650 — $1,800 market — meeting 4/23"]
- [e.g., "Fire chase on $4,200 delinquency at 12 Main — legal notice due 4/28"]
- [e.g., "Approve $6k HVAC at 48 Park — NOI risk from continued outages"]

## Output Format

Markdown scorecard + action list. 1 page executive, 1 page per property detail.

## Use Case

Portfolio owners with 10+ units who can't manually review every P&L every month. Sponsors managing multiple syndications who need an early-warning system.
