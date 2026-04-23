---
name: deal-memo-writer
description: Turns underwriting + feasibility + market data into an IC-ready memo in one click. Formatted, sourced, and ready to send to capital partners. Commits to a recommendation and fills gaps with [DATA NEEDED] placeholders rather than inventing numbers.
version: "1.0"
metadata:
  author: NextAutomation
---

# Deal Memo Writer

## What It Does

An IC-grade memo writer that synthesizes output from the Financial Analyst, Feasibility Analyst, and Market Analyst into a 6–8 page investment memo. Commits to a recommendation. Fills gaps with `[DATA NEEDED]` placeholders instead of inventing numbers. Produces markdown that converts cleanly to PDF.

## Key Benefit

Stitch your analysis into a partner-grade memo in 5 minutes instead of 5 hours.

## Input Required

| Parameter | Type | Required | Description |
|---|---|---|---|
| underwriting_output | string | Yes | Paste the Financial Analyst output |
| feasibility_output | string | Yes | Paste the Feasibility Analyst output |
| market_output | string | Yes | Paste the Market Analyst output |
| firm_profile | object | Yes | Fund name, strategy, min deal size, typical hold |
| deal_identity | object | Yes | Deal name, seller, broker, contact info |
| recommendation_override | enum | No | If the analyst disagrees with the model's call |

## Process

### Step 1 — Extract
From each input, pull:
- Key numbers (with source tag)
- Stress test outcomes
- Any flags raised
- Any `[DATA NEEDED]` items

### Step 2 — Synthesize thesis
Write 3–5 sentence deal thesis linking the market opportunity to the specific asset and the specific strategy. Reject generic thesis statements.

### Step 3 — Build memo (sections below)

### Step 4 — Recommendation
Land on one of:
- **STRONG BUY** — all three agents say green
- **CONDITIONAL** — spell out the specific condition (price cut, seller carry, lease-up milestone)
- **PASS** — with the single biggest reason

### Step 5 — Gap list
Aggregate every `[DATA NEEDED]` item into an appendix. This becomes the DD punch list.

## Output Structure

```markdown
# Investment Memo — [Deal Name]
[Firm] | [Date] | [Author]

## 1. Executive Summary
[3 bullets: what, why, ask]

## 2. Deal Thesis
[3–5 sentences connecting market + asset + strategy]

## 3. Recommendation
**[STRONG BUY / CONDITIONAL / PASS]**
[2 sentence rationale]

## 4. Financial Summary
[Table: price, NOI, cap, DSCR, IRR, EM]
[Sensitivity matrix]

## 5. Market Context
[From Market Analyst]

## 6. Feasibility & Risks
[From Feasibility Analyst + top 3 risks with mitigants]

## 7. Capital Stack
[Equity, debt, fees, waterfall]

## 8. Business Plan
[Year 1–5 plan]

## 9. Appendix: Data Gaps
[All [DATA NEEDED] items collected]
```

## Use Case

GPs packaging deals for co-investors and LPs. Solo investors presenting to lenders without hiring an analyst. Funds standardizing memo format across an acquisitions team.
