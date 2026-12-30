"""Детермінована база базових страв для агента створення рецептів.

Кожен запис стисло описує спосіб приготування та можливі доповнення.
Це основи для варіацій, а не готові рецепти з фіксованими пропорціями.
Описи адаптовано за матеріалами NHS і BBC Good Food. Посилання на
відповідні матеріали зберігаються у RECIPE_SOURCES.
"""

import json
import math

RECIPES: dict[str, str] = {
    "soup": (
        "Суп готують у рідині з овочів та інших інгредієнтів, які варять "
        "до м’якості. За бажанням частину або всі овочі можна подрібнити для супу-пюре."
    ),
    "pasta": (
        "Пасту відварюють у воді до бажаної готовності та з’єднують із соусом. "
        "Соус можна доповнити овочами, зеленню або іншими доступними інгредієнтами."
    ),
    "porridge": (
        "Крупу або вівсяні пластівці варять у воді чи молоці до м’якості. "
        "До готової каші можна додати фрукти, спеції або солоні овочеві добавки."
    ),
    "omelette": (
        "Яйця збивають і готують на пательні до застигання. "
        "До омлету можна додати попередньо приготовлені овочі, зелень або сир."
    ),
    "salad": (
        "Овочі нарізають, змішують у мисці та заправляють олією з оцтом або соком лимона. "
        "До салату можна додати готові бобові, зелень чи інші інгредієнти."
    ),
    "rice": (
        "Рис промивають і варять або готують під кришкою з водою до м’якості. "
        "Готовий рис можна поєднати з овочами, соусом чи іншими приготовленими продуктами."
    ),
    "stew": (
        "Овочі злегка обсмажують або кладуть у каструлю з невеликою кількістю рідини "
        "й тушкують до м’якості. До рагу можна додати готові бобові та спеції."
    ),
    "roastedvegetables": (
        "Овочі нарізають шматочками, заправляють олією та запікають у духовці "
        "до м’якості. Запечені овочі можна подавати окремо або додавати до пасти й салатів."
    ),
    "sandwich": (
        "На хліб кладуть начинку з готових до споживання продуктів і за потреби "
        "накривають другим шматком. Начинка може містити овочі, яйця або інші доступні продукти."
    ),
    "dressing": (
        "Для простої салатної заправки змішують олію з оцтом або лимонним соком. "
        "За бажанням додають гірчицю, подрібнену зелень чи спеції."
    ),
}

RECIPE_SOURCES: dict[str, str] = {
    "soup": "https://www.bbcgoodfood.com/recipes/1094667/italian-vegetable-soup",
    "pasta": "https://www.bbcgoodfood.com/recipes/frankie-pasta-bake",
    "porridge": "https://www.bbcgoodfood.com/us/recipes/perfect-porridge",
    "omelette": "https://www.bbcgoodfood.com/recipes/basic-omelette",
    "salad": "https://www.bbcgoodfood.com/recipes/jarred-chopped-salad",
    "rice": "https://www.bbcgoodfood.com/recipes/steamed-white-rice",
    "stew": "https://www.bbcgoodfood.com/recipes/1993645/vegetarian-casserole",
    "roastedvegetables": "https://www.bbcgoodfood.com/videos/how-to-roast-vegetables",
    "sandwich": "https://www.bbcgoodfood.com/recipes/just-egg-sandwiches",
    "dressing": "https://www.bbcgoodfood.com/glossary/vinaigrette-glossary",
}

# Назви описують можливі способи, а не дозволи користувача.
COOKING_METHODS: dict[str, tuple[str, ...]] = {
    "soup": ("boiling", "simmering"),
    "pasta": ("boiling",),
    "porridge": ("boiling", "simmering"),
    "omelette": ("pan_cooking",),
    "salad": ("no_heat",),
    "rice": ("boiling", "simmering"),
    "stew": ("stewing", "pan_cooking"),
    "roastedvegetables": ("baking",),
    "sandwich": ("no_heat",),
    "dressing": ("no_heat",),
}

NOT_FOUND = "NOT_FOUND"

RECIPE_ALIASES: dict[str, str] = {
    "суп": "soup",
    "паста": "pasta",
    "макарони": "pasta",
    "каша": "porridge",
    "вівсянка": "porridge",
    "омлет": "omelette",
    "салат": "salad",
    "рис": "rice",
    "рагу": "stew",
    "тушковані овочі": "stew",
    "запечені овочі": "roastedvegetables",
    "roasted vegetables": "roastedvegetables",
    "бутерброд": "sandwich",
    "сендвіч": "sandwich",
    "заправка": "dressing",
}


def normalize_name(name: str) -> str:
    """Нормалізує регістр, пробіли та роздільники назви для пошуку."""
    return " ".join(name.strip().casefold().replace("_", " ").replace("-", " ").split())


def lookup_recipe(name: str) -> str:
    """Return a basic dish description and its source by ID or Ukrainian name.

    Use this tool when a cooking foundation is needed for a new recipe.
    Args:
        name: Dish ID or Ukrainian name, such as "soup" or "суп".
    Returns:
        Description, possible cooking methods and source, or NOT_FOUND.
    """
    normalized = normalize_name(name)
    key = RECIPE_ALIASES.get(normalized, normalized.replace(" ", ""))
    if key not in RECIPES:
        return f"{NOT_FOUND}: немає перевірених даних про основу «{name}»."
    methods = ", ".join(COOKING_METHODS[key])
    return f"{key}: {RECIPES[key]} Способи: {methods}. Джерело: {RECIPE_SOURCES[key]}"


def scale_ingredients(recipe_json: str) -> str:
    """Scale ingredient quantities to a new serving count.

    Use this tool when a recipe must be resized. Pass a JSON string with
    base_servings, target_servings and ingredients. Each ingredient has
    name, quantity (a positive number) and unit (a string).
    Returns scaled ingredients as JSON, or a message starting with ERROR.
    """
    try:
        data = json.loads(recipe_json)
        if not isinstance(data, dict):
            raise ValueError
        base, target = data["base_servings"], data["target_servings"]
        items = data["ingredients"]

        def positive_number(value: object) -> bool:
            return (
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                and math.isfinite(value)
                and value > 0
            )

        if not positive_number(base) or not positive_number(target):
            raise ValueError
        if not isinstance(items, list) or not 1 <= len(items) <= 100:
            raise ValueError
        scaled = []
        for item in items:
            if not isinstance(item, dict):
                raise ValueError
            name, quantity, unit = item["name"], item["quantity"], item["unit"]
            if not isinstance(name, str) or not name.strip():
                raise ValueError
            if (
                not isinstance(unit, str)
                or not unit.strip()
                or not positive_number(quantity)
            ):
                raise ValueError
            amount = quantity * (target / base)
            if not math.isfinite(amount):
                raise ValueError
            scaled.append({"name": name, "quantity": round(amount, 4), "unit": unit})
        return json.dumps(
            {"servings": target, "ingredients": scaled}, ensure_ascii=False
        )
    except (TypeError, ValueError, KeyError, OverflowError, ZeroDivisionError):
        return "ERROR: перевірте порції та список інгредієнтів у JSON."
