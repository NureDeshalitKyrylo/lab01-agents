# ADK-агент створення рецептів

У `app/agent.py` визначено агента, інструкцію та інструменти
`lookup_recipe` і `scale_ingredients`. База в `app/environment.py`
повторює середовище власного агента.

Для запуску створіть локальний `.env` за зразком `.env.example`
та задайте ключ Gemini. Не додавайте ключ до Git.

```bash
uv sync --extra lint
uv run pytest tests/unit tests/integration
agents-cli lint
agents-cli run "Створи рецепт овочевого супу на 2 порції"
agents-cli playground
```

Наскрізний тест агента потребує ключа. Серверні тести A2A додатково
потребують `RUN_SERVER_E2E=1` та вільного порту 8000.
