# Власний агент створення рецептів

У цьому проєкті реалізовано цикл Observe, Reason, Act, Evaluate.
Доступні lookup_recipe, scale_ingredients і finish.

Створіть локальний .env за зразком .env.example та задайте ключ Gemini.
Ключ не додавайте до Git.

~~~bash
uv sync --locked
uv run pytest -q
uv run python demo_offline.py
uv run python main.py "Створи рецепт овочевого супу на 2 порції"
uv run python main.py "Створи рецепт овочевого супу на 2 порції" --mode oneshot
~~~

Сценарні приклади зберігаються в evidence/. Запуски через main.py
зберігають трасування у traces/.
