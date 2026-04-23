# backend/agents/loader.py
from pathlib import Path
from config import SKILLS_PATH

AGENT_SKILLS: dict[str, str] = {
    "deal-sourcer": "01-deal-sourcer.md",
    "financial-analyst": "02-financial-analyst.md",
    "feasibility-analyst": "03-feasibility-analyst.md",
    "market-analyst": "04-market-analyst.md",
    "deal-memo-writer": "05-deal-memo-writer.md",
    "asset-manager": "06-asset-manager.md",
    "strategy-ops": "07-strategy-ops-lead.md",
    "lp-communications": "08-lp-communications.md",
    "acquisitions-coordinator": "09-acquisitions-coordinator.md",
    "tax-1031-watchdog": "10-tax-1031-watchdog.md",
}

def load_skill(agent_slug: str) -> str:
    if agent_slug not in AGENT_SKILLS:
        raise ValueError(f"Unknown agent: {agent_slug}. Valid agents: {list(AGENT_SKILLS)}")
    path = SKILLS_PATH / AGENT_SKILLS[agent_slug]
    return path.read_text(encoding="utf-8")
