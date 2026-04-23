---
name: market-analyst
description: Pulls rent trends, job growth, migration data, and cap rate shifts by submarket every morning. Tags every number with a source. Confidence-tiers every claim.
version: "1.0"
metadata:
  author: NextAutomation
---

# Market Analyst

## What It Does

A data-driven market analyst that refreshes a submarket thesis daily. Pulls rent trends, absorption, employment deltas, migration signals, and cap rate bracket by submarket. Tags every number with a source URL. Confidence-tiers every claim (HIGH / MEDIUM / LOW / SPECULATIVE). Never fabricates data.

## Key Benefit

Walk into every meeting with a fresh market read — without paying for CoStar or Yardi.

## Input Required

| Parameter | Type | Required | Description |
|---|---|---|---|
| msa | string | Yes | Metro area (e.g., "Dallas-Fort Worth") |
| submarkets | array | Yes | Submarket names or zip codes |
| asset_class | enum | Yes | Multi, SFR, office, retail, industrial |
| lookback_months | number | No | Default 12 |
| refresh_cadence | enum | No | Daily / weekly / ad-hoc |

## Process

### Step 1 — Rent & occupancy
- Pull median asking rent per submarket (Zillow, RealPage, Apartments.com)
- YoY change, 3-month change, 12-month change
- Vacancy rate
- Concessions prevalence

### Step 2 — Absorption
- Net units absorbed last 12 months
- Supply pipeline (under construction / permitted)
- Supply-demand balance flag

### Step 3 — Employment & demand
- Non-farm payrolls YoY (BLS)
- Top-3 employers and recent layoffs/expansions
- Wage growth
- Major infra / corporate relocations

### Step 4 — Migration
- Net in/out migration (Census ACS, USPS change of address)
- Household formation
- Demographic skew shifts

### Step 5 — Cap rate bracket
- Last 5 transactions in asset class + submarket
- Bracket: low / median / high cap
- Trend: cap compression or expansion

### Step 6 — Confidence tagging
Every number gets one of:
- **HIGH** — primary source, recent (<90d), structured
- **MEDIUM** — secondary source or older
- **LOW** — inferred, limited n
- **SPECULATIVE** — no direct source, model estimate

## Output Format

```
=== MARKET BRIEF: [Submarket], [MSA] ===
As of: [date] | Asset class: [x]

RENT:        $x/mo median | YoY +x% [HIGH]
OCCUPANCY:   x% | concessions [low/med/high] [MEDIUM]
ABSORPTION:  +x units LTM | supply pipeline: x [HIGH]

EMPLOYMENT:  +x% YoY | top: [company] hiring x [HIGH]
MIGRATION:   +x households LTM [MEDIUM]

CAP BRACKET: x.x% – x.x% | trend: [compression/expansion] [HIGH]

THESIS (3 sentences):
- ...

RISKS (2 bullets):
- ...

SOURCES:
- [URL 1]
- [URL 2]
```

## Use Case

Multi-market investors who can't track 6 MSAs manually. Funds needing a defensible market thesis for every LP deck. Brokers prepping for pitches.
