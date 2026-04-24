# backend/tests/test_tools.py
from tools.definitions import AGENT_TOOLS, DATA_AGENTS

def test_data_agents_have_fred_tool():
    for slug in DATA_AGENTS:
        assert len(AGENT_TOOLS[slug]) == 1
        assert AGENT_TOOLS[slug][0]["name"] == "get_fred_series"

def test_non_data_agents_have_no_tools():
    for slug in ["deal-memo-writer", "strategy-ops", "lp-communications", "acquisitions-coordinator"]:
        assert AGENT_TOOLS[slug] == []

def test_fred_tool_schema_has_required_fields():
    schema = AGENT_TOOLS["market-analyst"][0]
    assert schema["name"] == "get_fred_series"
    assert "series_id" in schema["input_schema"]["properties"]
    assert "series_name" in schema["input_schema"]["properties"]
    assert schema["input_schema"]["required"] == ["series_id", "series_name"]

def test_all_agents_match_known_slugs():
    from agents.loader import AGENT_SKILLS
    assert set(AGENT_TOOLS.keys()) == set(AGENT_SKILLS.keys())
