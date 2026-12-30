import pytest
from agent.errors import DecisionError
from agent.loop import run_agent
from agent.reasoning import parse_decision


def scripted(decisions):
    queue = iter(decisions)
    return lambda goal, observations, step, max_steps: next(queue)


def test_lookup_then_finish():
    decide = scripted([
        {"action": "lookup_recipe", "arguments": {"name": "soup"}},
        {"action": "finish", "arguments": {"answer": "Готово"}},
    ])
    state = run_agent("Створи суп", decide=decide, verbose=False)
    assert state.stop_reason == "finish"
    assert state.llm_calls == 2
    assert state.observations[0].startswith("soup:")


def test_stops_at_max_steps():
    def endless(*args):
        return {"action": "lookup_recipe", "arguments": {"name": "soup"}}
    state = run_agent("Тест", decide=endless, max_steps=3, verbose=False)
    assert state.stop_reason == "max_steps"
    assert state.step == 3


def test_invalid_action_becomes_observation():
    decide = scripted([
        {"action": "unknown", "arguments": {}},
        {"action": "finish", "arguments": {"answer": "Готово"}},
    ])
    state = run_agent("Тест", decide=decide, verbose=False)
    assert state.observations[0].startswith("ERROR: unknown action")
    assert state.stop_reason == "finish"


def test_invalid_json():
    with pytest.raises(DecisionError):
        parse_decision("not json")


def test_llm_call_limit():
    def decide(*args):
        return {"action": "unknown", "arguments": {}}

    state = run_agent("Тест", decide=decide, max_llm_calls=2, verbose=False)
    assert state.stop_reason == "max_llm_calls"
    assert state.llm_calls == 2


def test_action_limit():
    def decide(*args):
        return {"action": "lookup_recipe", "arguments": {"name": "soup"}}

    state = run_agent("Тест", decide=decide, max_actions=1, verbose=False)
    assert state.stop_reason == "max_actions"
