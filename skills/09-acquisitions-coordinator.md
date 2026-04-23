---
name: acquisitions-coordinator
description: Once a deal is in contract, runs the diligence checklist, schedules inspections, chases lender docs, and keeps everyone on the closing calendar. The ops layer between signing and funding.
version: "1.0"
metadata:
  author: NextAutomation
---

# Acquisitions Coordinator

## What It Does

A transaction-coordinator agent that takes over once a deal goes under contract. Builds the diligence checklist tailored to the asset class, schedules third parties (inspector, appraiser, surveyor, environmental), tracks the lender doc list, monitors the closing calendar, and runs the daily chase list.

## Key Benefit

Close without a transaction coordinator and never miss a diligence deadline.

## Input Required

| Parameter | Type | Required | Description |
|---|---|---|---|
| contract | file/pdf | Yes | Fully executed PSA |
| asset_class | enum | Yes | SFR / multi / office / retail / industrial / land |
| closing_date | date | Yes | Target close date |
| dd_period | number | Yes | Inspection period in days |
| financing | object | Yes | Lender, loan type, rate-lock date |
| team | object | Yes | Legal, insurance, title, PM contacts |

## Process

### Step 1 — Build checklist
Generate DD checklist (80+ items tailored to asset class). Groups:
- Physical (inspections, environmental, roof, MEP)
- Financial (T12, rent roll, bank statements, T3)
- Legal (title, survey, leases, service contracts)
- Entitlement (zoning, permits, CO, code violations)
- Insurance (binder, loss runs, flood)
- Lender (app, appraisal, commitment, closing docs)

Each item gets: owner, status, due date, dependency.

### Step 2 — Kickoff emails
Draft outbound emails to:
- Seller / broker (DD requests list)
- Inspector (schedule + scope)
- Lender (app package)
- Title (order title + survey)
- Insurance (binder order)
- Attorney (engagement + scope)

### Step 3 — Daily chase list
Every morning, produce:
- Items due today
- Items 48h overdue
- Items blocking critical path
- Unresponsive parties (>72h silent)

For each, draft the follow-up (email / text / call script).

### Step 4 — Critical path tracking
Track items that block close if slipped:
- Title clear
- Appraisal value
- Loan commitment
- Insurance binder
- Final walkthrough

Flag any path risk to close date.

### Step 5 — Money & wire prep
T-5 to close:
- Confirm wire instructions received and verified
- Final closing statement reconciled
- Certified funds timing
- Post-close doc distribution plan

### Step 6 — Close-out
At close:
- Final checklist status
- Post-close to-dos (W-9s, rent roll transfer, utility switchover, tenant welcome letter trigger)

## Output Format

Live markdown dashboard with:
- Days to close
- Checklist % complete
- Daily chase list (top)
- Critical path status (green/yellow/red)
- Drafted emails ready to send

## Use Case

Investors closing 2+ deals a quarter without a full-time TC. Sponsors running multiple concurrent closings. Solo GPs who lose a day a week to chasing.
