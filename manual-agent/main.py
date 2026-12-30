"""CLI власного агента та базової лінії."""

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from agent.loop import run_agent
from agent.state import AgentState
from baseline import one_shot_answer


def save_trace(state: AgentState) -> Path:
    """Зберігає трасування без конфігурації та ключів."""
    directory = Path(__file__).resolve().parent / "traces"
    directory.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    path = directory / f"trace_{stamp}_{uuid4().hex[:8]}.json"
    payload = {
        "goal": state.goal, "stop_reason": state.stop_reason, "steps": state.step,
        "llm_calls": state.llm_calls, "final_answer": state.final_answer,
        "trace": state.trace,
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description="Агент створення рецептів")
    parser.add_argument("goal")
    parser.add_argument("--mode", choices=["agent", "oneshot"], default="agent")
    args = parser.parse_args()
    started = time.perf_counter()
    if args.mode == "oneshot":
        try:
            print(one_shot_answer(args.goal))
        except Exception as exc:
            parser.exit(1, f"Помилка виклику моделі ({type(exc).__name__}). Перевірте .env і мережу.\n")
        print(f"[one-shot] LLM calls: 1, time: {time.perf_counter() - started:.2f} s")
        return
    state = run_agent(args.goal)
    print(f"\nFINAL ANSWER:\n{state.final_answer}")
    print(f"[agent] steps: {state.step}, LLM calls: {state.llm_calls}, "
          f"stop: {state.stop_reason}, time: {time.perf_counter() - started:.2f} s")
    print(f"Trace saved: {save_trace(state)}")


if __name__ == "__main__":
    main()
