---
name: feasibility-analyst
description: Checks zoning, rent comps, entitlement risk, and flood maps before you waste a week on a deal. Runs envelope math and tells you if the deal is even legal, then scores feasibility risk from low to kill.
version: "1.0"
metadata:
  author: NextAutomation
---

# Feasibility Analyst

## What It Does

A feasibility agent that runs the *"is this deal even legal?"* check before you burn engineering or legal spend. Pulls zoning, overlays, FAR/setbacks/height limits, rent comps, entitlement pathway, flood zone, and environmental overlays. Scores the site's risk tier and tells you PROCEED / RENEGOTIATE / WALK.

## Key Benefit

Kill unbuildable deals in 10 minutes instead of 10 days — before you've paid for a feasibility study.

## Input Required

| Parameter | Type | Required | Description |
|---|---|---|---|
| address | string | Yes | Full property address |
| parcel_id | string | No | APN/parcel if known — speeds zoning lookup |
| intended_use | enum | Yes | As-is hold / value-add / change-of-use / ground-up |
| proposed_unit_count | number | No | For development or reposition |
| proposed_height | number | No | Stories or feet |
| asset_class | enum | Yes | SFR, multi, mixed-use, retail, industrial, land |

## Process

### Step 1 — Zoning pull
- Current zoning district + permitted uses
- Underlying FAR, max height, setbacks, parking ratio
- Overlay districts (historic, coastal, transit)
- By-right vs conditional-use vs variance path

### Step 2 — Envelope math
Given the zoning limits, compute the max buildable:
- Max GBA = lot area × FAR (net of setbacks)
- Max units = lot area / min-lot-per-unit (or density cap)
- Compare to *intended*. Flag over-builds.

### Step 3 — Rent comps
Pull 5–10 recent leases or in-place rents for the asset class within 0.5 mi. Score:
- Median rent/SF
- Absorption velocity
- Concession rate

### Step 4 — Entitlement risk
Score the entitlement path:
- **LOW** — by-right, no overlays, no special permits
- **MEDIUM** — admin approval required, overlay layers
- **HIGH** — planning commission, variance, community meeting
- **KILL** — prohibited use, historic landmark, coastal commission

### Step 5 — Environmental overlays
- FEMA flood zone (A/V = HIGH, X = LOW)
- Wetlands, coastal, seismic
- Known contamination (Phase I trigger)

### Step 6 — Recommendation

```
FEASIBILITY BRIEF
Address: [x]
Intended use: [x]

ZONING:        [district] | FAR x | Height x | [BY-RIGHT / CUP / VARIANCE]
MAX ENVELOPE:  x units, x SF GBA — [fits / exceeds] intended
RENT:          $x/SF median | absorption [FAST/AVG/SLOW]
ENTITLEMENT:   [LOW/MED/HIGH/KILL]
ENVIRONMENTAL: Flood [X] | Wetlands [Y/N] | Seismic [tier]

OVERALL RISK:  [LOW / MEDIUM / HIGH / KILL]

FLAGS:
- [any blockers]

RECOMMENDATION: PROCEED | RENEGOTIATE | WALK
Reason: [2 sentences]
```

## Use Case

Value-add and development investors screening sites before committing engineering spend. Buyers who want a second opinion on a broker's OM before going under contract.
