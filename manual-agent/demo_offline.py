import json
from pathlib import Path

from agent.loop import run_agent
from agent.state import AgentState


def save_evidence(name: str, state: AgentState) -> None:
    directory = Path(__file__).resolve().parent / "evidence"
    directory.mkdir(exist_ok=True)
    payload = {
        "mode": "scripted_offline",
        "goal": state.goal,
        "stop_reason": state.stop_reason,
        "steps": state.step,
        "simulated_llm_calls": state.llm_calls,
        "final_answer": state.final_answer,
        "trace": state.trace,
    }
    (directory / f"{name}.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def main() -> None:
    recipe_json = json.dumps(
        {"base_servings": 2, "target_servings": 4,
         "ingredients": [{"name": "рис", "quantity": 100, "unit": "г"}]},
        ensure_ascii=False,
    )
    decisions = iter([
        {"action": "lookup_recipe", "arguments": {"name": "rice"},
         "decision_summary": "Потрібна основа для рису."},
        {"action": "scale_ingredients", "arguments": {"recipe_json": recipe_json},
         "decision_summary": "Потрібно перерахувати порції."},
        {"action": "finish", "arguments": {"answer": "На 4 порції потрібно 200 г рису."},
         "decision_summary": "Перерахунок завершено."},
    ])
    state = run_agent("Перерахуй 100 г рису з 2 на 4 порції.",
                      decide=lambda *args: next(decisions))
    save_evidence("multistep", state)

    rejected = iter([
        {"action": "unknown", "arguments": {}},
        {"action": "finish", "arguments": {"answer": "Дію відхилено."}},
    ])
    save_evidence("invalid_action", run_agent(
        "Перевірка невідомої дії", decide=lambda *args: next(rejected)
    ))
    save_evidence("max_steps", run_agent(
        "Перевірка ліміту", max_steps=3,
        decide=lambda *args: {"action": "lookup_recipe", "arguments": {"name": "soup"}},
    ))


if __name__ == "__main__":
    main()