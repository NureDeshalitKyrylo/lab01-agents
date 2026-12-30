# Лабораторна робота №1

Тема — AI-агент для створення рецептів із заданих інгредієнтів.
Агент використовує базові кулінарні основи, враховує порції, дієтичні
обмеження та дозволені способи приготування. Перевірка дієтичної
відповідності нових рецептів наразі залежить від моделі.

## Структура

- `manual-agent/` — власний цикл, JSON-контракт, валідатор і one-shot.
- `adk-agent/` — реалізація Google ADK, створена через Agents CLI.
- `manual-agent/evidence/` — трасування сценарних запусків без API.
- `experiment.py` — експеримент A–E для трьох систем.
- `REPORT.md` та `AGENT-CARD.md` — звіт і паспорт зі статусом перевірок.

## Запуск

Потрібні Python 3.12, uv та Google Agents CLI. Для живих запусків
заповніть локальні `.env` у двох проєктах за зразками `.env.example`.
Задайте `GEMINI_API_KEY` і доступну вашому ключу модель `GEMINI_MODEL`.
Файли `.env` ігноруються Git.

```bash
cd manual-agent
uv sync
uv run pytest -q
uv run python demo_offline.py
uv run python main.py "Створи овочевий суп на 2 порції"
uv run python main.py "Створи овочевий суп на 2 порції" --mode oneshot
cd ../adk-agent
uv sync --extra lint
uv run pytest tests/unit tests/integration -q
agents-cli lint
agents-cli run "Створи овочевий суп на 2 порції"
agents-cli playground
```

Із кореня лабораторної команди експерименту мають вигляд

```bash
uv run --project adk-agent python experiment.py
uv run --project adk-agent python experiment.py --live
uv run --project adk-agent python experiment.py --live --repeats 3
```

Перший запуск лише показує запити. Прапорець `--live` запускає платні
або квотовані API-виклики. Результати зберігаються у `results/`.
Правильність, обґрунтованість і галюцинації оцінюють вручну за джерелами.
Для ADK лічильник показує кількість подій відповіді моделі, тому
внутрішні повтори SDK до нього можуть не потрапити.

Сценарні трасування не є результатами Gemini. Живі запуски потребують
ключа й доступу до моделі. Не публікуйте `.env` або приватні запити.
