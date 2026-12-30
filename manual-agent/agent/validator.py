"""Перевірка білого списку дій перед виконанням."""

from .errors import DecisionError

ALLOWED_ACTIONS: dict[str, set[str]] = {
    "lookup_recipe": {"name"},
    "scale_ingredients": {"recipe_json"},
    "finish": {"answer"},
}


def validate_decision(decision: dict) -> None:
    """Перевіряє дію та непорожні рядкові аргументи."""
    if not isinstance(decision, dict):
        raise DecisionError("decision must be an object")
    action = decision.get("action")
    if not isinstance(action, str) or action not in ALLOWED_ACTIONS:
        raise DecisionError(f"unknown action: {action!r}")
    arguments = decision.get("arguments")
    if not isinstance(arguments, dict):
        raise DecisionError("arguments must be a JSON object")
    required = ALLOWED_ACTIONS[action]
    if missing := required - arguments.keys():
        raise DecisionError(f"missing arguments for {action}: {sorted(missing)}")
    if extra := arguments.keys() - required:
        raise DecisionError(f"unexpected arguments for {action}: {sorted(extra)}")
    for key in required:
        value = arguments[key]
        if not isinstance(value, str) or not value.strip():
            raise DecisionError(f"argument {key!r} must be a non-empty string")
    if "decision_summary" in decision and not isinstance(decision["decision_summary"], str):
        raise DecisionError("decision_summary must be a string")