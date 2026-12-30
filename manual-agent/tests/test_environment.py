from agent.environment import COOKING_METHODS, RECIPE_SOURCES, RECIPES, lookup_recipe


def test_known_recipe():
    assert lookup_recipe(" СУП ").startswith("soup:")


def test_missing_recipe():
    assert lookup_recipe("невідома страва").startswith("NOT_FOUND")


def test_reference_data_complete():
    assert 5 <= len(RECIPES) <= 10
    assert set(RECIPES) == set(RECIPE_SOURCES) == set(COOKING_METHODS)
