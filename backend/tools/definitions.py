# backend/tools/definitions.py

FRED_TOOL_SCHEMA = {
    "name": "get_fred_series",
    "description": (
        "Fetch the latest values for a FRED economic data series. "
        "Use this to get current mortgage rates, CPI, interest rates, rent indices, "
        "housing price indices, and other economic indicators for US and India markets. "
        "Key US series: MORTGAGE30US (30yr mortgage), FEDFUNDS (fed funds rate), "
        "CPIAUCSL (US CPI), RRVRUSQ156N (rental vacancy), CSUSHPINSA (Case-Shiller HPI). "
        "Key India series: INDCPIALLMINMEI (India CPI), INTDSRINM193N (India lending rate), "
        "INDIRLTLT01STM (India long-term rates)."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "series_id": {
                "type": "string",
                "description": "FRED series ID, e.g. MORTGAGE30US, CPIAUCSL, FEDFUNDS, INDCPIALLMINMEI",
            },
            "series_name": {
                "type": "string",
                "description": "Human-readable name shown to the user while fetching, e.g. '30-year mortgage rate'",
            },
            "limit": {
                "type": "integer",
                "description": "Number of most recent observations to return (default 3)",
                "default": 3,
            },
        },
        "required": ["series_id", "series_name"],
    },
}

DATA_AGENTS = {
    "market-analyst",
    "financial-analyst",
    "feasibility-analyst",
    "deal-sourcer",
    "asset-manager",
    "tax-1031-watchdog",
}

_ALL_SLUGS = [
    "deal-sourcer",
    "market-analyst",
    "financial-analyst",
    "feasibility-analyst",
    "deal-memo-writer",
    "asset-manager",
    "strategy-ops",
    "lp-communications",
    "acquisitions-coordinator",
    "tax-1031-watchdog",
]

AGENT_TOOLS: dict[str, list[dict]] = {
    slug: [FRED_TOOL_SCHEMA] if slug in DATA_AGENTS else []
    for slug in _ALL_SLUGS
}
