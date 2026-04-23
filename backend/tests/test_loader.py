# backend/tests/test_loader.py
import pytest
from pathlib import Path
from agents.loader import load_skill, AGENT_SKILLS

def test_all_agent_slugs_have_skill_files():
    skills_path = Path(__file__).parent.parent.parent / "skills"
    for slug, filename in AGENT_SKILLS.items():
        path = skills_path / filename
        assert path.exists(), f"Missing skill file for {slug}: {filename}"

def test_load_skill_returns_string():
    content = load_skill("deal-sourcer")
    assert isinstance(content, str)
    assert len(content) > 100

def test_load_skill_contains_agent_name():
    content = load_skill("financial-analyst")
    assert "Financial Analyst" in content

def test_load_skill_raises_for_unknown_agent():
    with pytest.raises(ValueError, match="Unknown agent"):
        load_skill("nonexistent-agent")
