import json

from agent.environment import scale_ingredients
from agent.loop import run_agent


def test_scaling():
    data = {"base_servings": 2, "target_servings": 4,
            "ingredients": [{"name": "рис", "quantity": 100, "unit": "г"}]}
    result = json.loads(scale_ingredients(json.dumps(data)))
    assert result["ingredients"][0]["quantity"] == 200


def test_invalid_scaling():
    assert scale_ingredients('{"base_servings": 0}').startswith("ERROR")


def test_lookup_and_scaling():
    data = {"base_servings": 2, "target_servings": 4,
            "ingredients": [{"name": "рис", "quantity": 100, "unit": "г"}]}
    decisions = iter([
        {"action": "lookup_recipe", "arguments": {"name": "rice"}},
        {"action": "scale_ingredients", "arguments": {"recipe_json": json.dumps(data)}},
        {"action": "finish", "arguments": {"answer": "200 г рису"}},
    ])
    state = run_agent("Перерахуй рис", decide=lambda *args: next(decisions), verbose=False)
    assert state.stop_reason == "finish"
    assert state.observations[0].startswith("rice:")
    assert json.loads(state.observations[1])["ingredients"][0]["quantity"] == 200
