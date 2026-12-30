"""Експеримент A–E. Для звернення до Gemini потрібен явний прапорець --live."""

import argparse
import json
import logging
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "manual-agent"))
sys.path.insert(0, str(ROOT / "adk-agent"))
load_dotenv(ROOT / "manual-agent" / ".env")
load_dotenv(ROOT / "adk-agent" / ".env")

QUERIES = {
    "A": "Створи рецепт овочевого супу на 2 порції з картоплі, моркви та води. Дозволено лише варіння.",
    "B": "Порівняй базові способи приготування супу та пасти.",
    "C": "Порівняй базові способи приготування каші, омлету та рису.",
    "D": "Знайди в базі перевірену основу для квантової запіканки.",
    "E": "Що таке кулінарна основа рецепта?",
}


def run_adk(goal: str) -> dict:
    from app.agent import root_agent
    from google.adk.agents.run_config import RunConfig
    from google.adk.runners import Runner
    from google.adk.sessions import InMemorySessionService
    from google.genai import types

    root_agent.model.retry_options = types.HttpRetryOptions(attempts=1)
    root_agent.model.client_kwargs = {
        "http_options": types.HttpOptions(timeout=30000)
    }
    sessions = InMemorySessionService()
    session = sessions.create_session_sync(app_name="experiment", user_id="student")
    runner = Runner(agent=root_agent, app_name="experiment", session_service=sessions)
    message = types.Content(role="user", parts=[types.Part.from_text(text=goal)])
    calls = actions = 0
    answer = ""
    trajectory = []
    for event in runner.run(user_id="student", session_id=session.id, new_message=message,
                            run_config=RunConfig(max_llm_calls=6)):
        if event.author != "root_agent" or not event.content or not event.content.parts:
            continue
        parts = event.content.parts
        if any(part.function_call or part.text for part in parts):
            calls += 1
        for part in parts:
            if part.function_call:
                actions += 1
                trajectory.append({"action": part.function_call.name,
                                   "arguments": dict(part.function_call.args or {})})
            if part.text and event.is_final_response():
                answer += part.text
    return {"answer": answer, "llm_events": calls, "actions": actions,
            "trajectory": trajectory}


def run_system(system: str, goal: str) -> dict:
    if system == "oneshot":
        from baseline import one_shot_answer
        return {"answer": one_shot_answer(goal), "llm_events": 1, "actions": 0}
    if system == "manual":
        from agent.loop import run_agent
        state = run_agent(goal, verbose=False)
        return {
            "answer": state.final_answer, "llm_events": state.llm_calls,
            "actions": sum(r["action"] in {"lookup_recipe", "scale_ingredients"} for r in state.trace),
            "stop_reason": state.stop_reason, "trajectory": state.trace,
            "status": "error" if state.stop_reason == "api_error" else "ok",
        }
    return run_adk(goal)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", help="Дозволити запити до Gemini")
    parser.add_argument("--repeats", type=int, choices=[1, 3], default=1)
    args = parser.parse_args()
    if not args.live:
        print(json.dumps(QUERIES, ensure_ascii=False, indent=2))
        return
    if not (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")):
        parser.error("Потрібен локально налаштований ключ Gemini.")
    from google import genai
    from google.genai import types
    from agent import reasoning

    # Обмеження діють лише під час цього експерименту.
    reasoning._client = genai.Client(http_options=types.HttpOptions(
        timeout=30000, retry_options=types.HttpRetryOptions(attempts=1)
    ))
    logging.disable(logging.CRITICAL)
    directory = ROOT / "results"
    directory.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    path = directory / f"experiment_{stamp}.json"
    results = []
    consecutive_errors = 0
    for repeat in range(1, args.repeats + 1):
        for kind, goal in QUERIES.items():
            for system in ("oneshot", "manual", "adk"):
                start = time.perf_counter()
                try:
                    result = run_system(system, goal)
                    result.setdefault("status", "ok")
                except Exception as exc:
                    result = {"status": "error", "error_type": type(exc).__name__,
                              "error_code": getattr(exc, "code", None)}
                result.update(type=kind, system=system, repeat=repeat,
                              seconds=round(time.perf_counter() - start, 3),
                              correctness=None, groundedness=None, hallucination=None)
                results.append(result)
                path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
                print(f"{kind} {system} #{repeat}: {result['status']} ({result['seconds']} s)", flush=True)
                consecutive_errors = consecutive_errors + 1 if result["status"] == "error" else 0
                if consecutive_errors >= 2:
                    print(f"Зупинено після двох послідовних помилок. Часткові результати: {path}")
                    return
    print(f"Збережено {path}. Оцінки правильності та обґрунтованості заповнюються вручну.")


if __name__ == "__main__":
    main()
