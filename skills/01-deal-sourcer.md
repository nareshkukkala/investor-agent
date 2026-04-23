---
name: deal-sourcer
description: Scrapes MLS, off-market lists, broker emails, and WhatsApp groups, filters every lead through your buy box, and surfaces the 3 deals a week that actually fit. Scores fit across weighted criteria and flags motivated-seller signals.
version: "1.0"
metadata:
  author: NextAutomation
---

# Deal Sourcer

## What It Does

A sourcing agent that ingests raw leads from every channel an investor touches — MLS exports, broker forwards, wholesaler blasts, WhatsApp/Slack groups, off-market scraped lists — normalizes owner and address data, filters through your buy box, scores fit, flags motivated-seller signals, and returns a ranked weekly shortlist with a recommended outreach angle per lead.

## Key Benefit

Cut 100 raw leads down to 3 pre-qualified deals per week without hiring a sourcer. The morning filter runs before you open your laptop.

## Input Required

| Parameter | Type | Required | Description |
|---|---|---|---|
| buy_box | object | Yes | Property type, market(s), price band, must-haves, dealbreakers |
| lead_sources | array | Yes | Raw exports, pasted emails, CSVs, screenshots of broker forwards |
| deal_flow_target | number | No | Target qualified leads per week (default 10) |
| outreach_style | enum | No | Cold-direct / warm-value / partner-referral (default warm-value) |

## Process

### Step 1 — Normalize
- Strip duplicates across sources (fuzzy match on address + owner)
- Extract: address, owner, price, asset type, size, year built, source, date seen
- Tag source confidence (MLS = HIGH, wholesaler blast = LOW)

### Step 2 — Filter
- Hard fail any dealbreaker (flood zone, HOA cap, litigation)
- Score must-haves on a 0–10 scale, weighted per buy box
- Drop anything scoring <5 overall

### Step 3 — Distress signals
Flag any of:
- Days on market > 90
- Price cuts > 2
- Estate sale / probate / divorce keywords
- Tax delinquency language
- Owner out-of-state + long hold
- Expired listings re-listed

### Step 4 — Rank
Sort remaining leads by composite (fit score × distress weight × source confidence). Cap at `deal_flow_target`.

### Step 5 — Outreach angle
For each ranked lead, draft a 1-line outreach angle grounded in the distress signal or fit profile (e.g., *"owner holds 3 other rentals in Dallas — likely responsive to a portfolio-level offer"*).

## Output Format

Markdown table + a short narrative:

```
| # | Address | Asset | Price | Fit | Distress | Angle |
|---|---------|-------|-------|-----|----------|-------|
| 1 | 123 Main | 4-plex | $680k | 8.5 | Price cut x2 | ...  |
```

Followed by:
- Why these 10 (3 sentences)
- What got filtered out and why (2 sentences)
- What's thin this week (1 sentence — tells you where to open a new source)

## Use Case

Investors seeing <5 real deals a month because manual sourcing eats Monday mornings. Funds scaling deal flow without adding analyst headcount.
