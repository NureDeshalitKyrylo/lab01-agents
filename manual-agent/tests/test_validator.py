import pytest
from agent.errors import DecisionError
from agent.validator import validate_decision


def test_valid_lookup():
    validate_decision({"action": "lookup_recipe", "arguments": {"name": "soup"}})


@pytest.mark.parametrize("decision", [
    {"action": "unknown", "arguments": {}},
    {"action": "lookup_recipe", "arguments": {}},
    {"action": "lookup_recipe", "arguments": {"name": 42}},
    {"action": "finish"},
    {"action": "finish", "arguments": {"answer": " "}},
    {"action": [], "arguments": {}},
])
def test_invalid_decisions(decision):
    with pytest.raises(DecisionError):
        validate_decision(decision)
