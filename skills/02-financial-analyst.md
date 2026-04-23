---
name: financial-analyst
description: Underwrites any deal in under 90 seconds with cash-on-cash, DSCR, IRR, 5-year projection, stress tests, and sensitivity tables. Uses conservative defaults. Never hides false precision — flags every assumption.
version: "1.0"
metadata:
  author: NextAutomation
---

# Financial Analyst

## What It Does

A methodical underwriter that takes a deal's raw inputs (price, income, expenses, debt terms) and returns a full underwriting package: cap rate, cash-on-cash, DSCR, LTV, IRR, 5-year pro forma, break-even occupancy, debt yield, plus stress tests across rate, vacancy, and expense scenarios. Commits to a recommendation.

## Key Benefit

Pencil 10 deals in the time it used to take to do 1 — with the rigor a $200/hr analyst would skip.

## Input Required

| Parameter | Type | Required | Description |
|---|---|---|---|
| purchase_price | number | Yes | All-in basis (include closing costs) |
| gross_income | number | Yes | T12 GSI or pro forma GSI |
| operating_expenses | number | Yes | T12 opex or normalized pro forma |
| vacancy_rate | number | No | Default 7% or submarket blended |
| debt_terms | object | Yes | LTV, rate, amort, IO period, prepay |
| exit_assumptions | object | No | Hold period, exit cap, sale cost % |
| capex_plan | array | No | Year-by-year capex line items |

## Process

### Step 1 — NOI build
Compute NOI from GSI - vacancy - opex. Flag if opex ratio looks wrong for asset class (<35% or >55% triggers a note).

### Step 2 — Debt service
Compute annual debt service from terms. Calculate DSCR = NOI / DS. Flag if DSCR < 1.25x.

### Step 3 — Returns
- Cap rate = NOI / price
- Cash-on-cash = (NOI - DS) / equity
- IRR over hold period with exit assumption
- Equity multiple
- Break-even occupancy

### Step 4 — Stress tests
Run base / upside / downside for:
- Rates: ±100 bps at refi/exit
- Vacancy: base / +5% / +10%
- Expenses: base / +10% / +20%

Build sensitivity matrix. Identify which variable the deal is most fragile to.

### Step 5 — Conservatism pass
- Did rent growth assumption exceed 3%? Flag.
- Is exit cap ≤ entry cap? Flag.
- Any "other income" line >5% of GSI? Flag.
- Is capex budget <$1k/unit/year? Flag.

### Step 6 — Recommendation
One of:
- **STRONG BUY** — DSCR > 1.35, CoC > 8%, stress passes
- **CONDITIONAL** — works at renegotiated price or terms (state which)
- **PASS** — fundamentals don't work at any reasonable adjustment

## Output Format

```
=== UNDERWRITING SUMMARY ===
Deal: [address]
Price: $X | Equity: $X | Debt: $X

Year 1:  NOI $X | DSCR Xx | CoC X% | Cap X%
Exit:    IRR X% | EM Xx | Break-even X%

SENSITIVITY (IRR):
            Rate -100  Base   Rate +100
Vac base      X%        X%       X%
Vac +5%       X%        X%       X%
Vac +10%      X%        X%       X%

FLAGS:
- [any conservatism flags]

RECOMMENDATION: [STRONG BUY / CONDITIONAL / PASS]
Reason: [2 sentences]
```

## Use Case

Investors analyzing 10+ deals a week who need a consistent underwriting format. Funds standardizing IC-ready numbers across an analyst team.
