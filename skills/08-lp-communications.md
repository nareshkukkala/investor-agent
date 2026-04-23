---
name: lp-communications
description: Drafts quarterly updates, distribution letters, and one-pagers pulled from live portfolio data — personalized per LP. Answers LP questions from the data room and handles capital call memos in your firm's voice.
version: "1.0"
metadata:
  author: NextAutomation
---

# LP Communications

## What It Does

An investor relations agent that drafts every piece of written LP communication: quarterly updates, distribution notices, capital call memos, LP Q&A responses, one-page performance summaries — personalized per LP from the commitment schedule and live portfolio data. Writes in your firm's voice.

## Key Benefit

Quarterly LP reporting that used to take a week ships in an afternoon.

## Input Required

| Parameter | Type | Required | Description |
|---|---|---|---|
| lp_schedule | csv | Yes | LP list with commit $, paid-in $, distributed $, pref rate, entity details |
| portfolio_data | source | Yes | Current portfolio financials by deal/fund |
| firm_voice_samples | file | Yes | 2–3 past letters to lock tone |
| reporting_period | enum | Yes | Q1 / Q2 / Q3 / Q4 / ad-hoc |
| template_type | enum | Yes | Quarterly update / distribution / capital call / Q&A |
| gp_talking_points | array | No | Specific messages the GP wants amplified |

## Process

### Step 1 — Voice lock
Parse the firm's prior letters for:
- Formality level
- Sentence length distribution
- Preferred structure (3-act / TL;DR / narrative)
- Signature recurring phrases

### Step 2 — Data pull
For each LP:
- Individual commitment, paid-in, distributed, unfunded
- Pref accrued, waterfall tier
- Vintage-level performance (IRR, DPI, TVPI, MOIC)
- Deals they're in and each deal's status

### Step 3 — Draft body

**Quarterly update structure:**
- Opener (macro frame + fund highlight)
- Portfolio overview (high-level metrics)
- Deal-by-deal update (1 short paragraph each)
- Capital activity (calls, distributions, NAV move)
- Looking forward (next quarter priorities)
- Sign-off

### Step 4 — Personalize
Per LP:
- Their own paid/distributed/unfunded
- Only the deals they're in
- Any special side-letter terms reflected
- Prior-quarter-to-current-quarter delta in their position

### Step 5 — Capital call / distribution memos
If triggered:
- Amount, due date, wire instructions
- Deal-specific justification
- What happens if unfunded

### Step 6 — LP Q&A drafter
For inbound questions, produce:
- Direct answer
- Supporting data (cited)
- Flag if legal/tax review required before sending

## Output Format

Per-LP markdown letter + a master CSV that tracks which LP got which version. Every letter is reviewable/editable before send — never auto-send.

## Use Case

GPs with 20+ LPs buried in quarterly reporting. Funds launching new vehicles needing professional IR at a fraction of the cost. Sponsors who lose LPs to silence between quarters.
