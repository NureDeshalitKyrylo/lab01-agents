from app.agent import root_agent
from app.environment import lookup_recipe, scale_ingredients


def test_lookup_known():
    assert lookup_recipe(" суп ").startswith("soup:")


def test_lookup_missing():
    assert lookup_recipe("невідома основа").startswith("NOT_FOUND")


def test_agent_has_recipe_tool():
    assert root_agent.tools == [lookup_recipe, scale_ingredients]
