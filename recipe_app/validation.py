"""Check a converted recipe against the main rules in the recipe repository's AGENTS.md."""
from __future__ import annotations

import re
import tomllib

ALLOWED_CATEGORIES = {
    "Appetizer", "Baking", "Bread", "Breakfast", "Cake", "Dessert",
    "Dinner", "Salad", "Sauce", "Side", "Snack",
}
REQUIRED_KEYS = (
    "author", "title", "date", "description", "tags", "categories", "image",
    "prepTime", "cookTime", "chillTime", "restTime", "recipeYield", "ingredients",
)
FORBIDDEN_PATTERNS = (
    (r"\b\d+(?:\.\d+)?\s*oz\b", "ounces (use g)"),
    (r"\b\d+(?:\.\d+)?\s*lbs?\b", "pounds (use g/kg)"),
    (r"°F", "Fahrenheit (use °C)"),
    (r"\binch(?:es)?\b", "inches (use cm)"),
    (r"\b(?:pints?|quarts?)\b", "pints/quarts (use dl/ml)"),
    (r"\bTbsp\b|\btbps\b", "Tbsp (use tbsp)"),
    (r"\bkosher\b", "kosher salt (use salt)"),
    (r"[½⅓¼¾⅔⅛]", "unicode fractions (use 1/2)"),
    (r"^## Notes:", "'## Notes:' (no colon)"),
)
_FLOW_BLOCK = re.compile(r"\{\{<\s*recipe-flow\s*>\}\}(.*?)\{\{<\s*/recipe-flow\s*>\}\}", re.S)
_FLOW_STEP = re.compile(r"^\s*-\s*\[\s*(\d+)\s*,\s*(\d+)\s*,")


def _check_flow_table(block: str, number: int) -> list[str]:
    """Mirror the validation done by the recipe-flow shortcode, which fails the Hugo build."""
    issues = []
    section = None
    ingredient_rows = 0
    steps: list[tuple[int, int]] = []
    for line in block.splitlines():
        header = re.match(r"^(\w+):", line)
        if header:
            section = header.group(1)
            continue
        if section == "ingredients" and re.match(r"^\s*-\s", line):
            ingredient_rows += 1
        elif section == "steps":
            match = _FLOW_STEP.match(line)
            if match:
                steps.append((int(match.group(1)), int(match.group(2))))
            elif line.strip():
                issues.append(f"At a glance table {number}: step must be [first, last, \"text\"]: {line.strip()}")

    if ingredient_rows == 0:
        issues.append(f"At a glance table {number}: no ingredient rows.")
    for i, (first, last) in enumerate(steps, start=1):
        if first < 1 or last > ingredient_rows or first > last:
            issues.append(f"At a glance table {number}: step {i} [{first}, {last}] is outside rows 1-{ingredient_rows}.")
    for i, (a_first, a_last) in enumerate(steps):
        for j in range(i + 1, len(steps)):
            b_first, b_last = steps[j]
            overlaps = a_first <= b_last and b_first <= a_last
            nested = b_first <= a_first and a_last <= b_last
            if overlaps and not nested:
                issues.append(
                    f"At a glance table {number}: step {i + 1} [{a_first}, {a_last}] overlaps "
                    f"later step {j + 1} [{b_first}, {b_last}] without being nested inside it."
                )
    return issues


def validate_recipe(recipe: str) -> list[str]:
    """Return human-readable rule violations; an empty list means no issues were found."""
    text = recipe.replace("\r\n", "\n")
    match = re.match(r"\+\+\+\n(.*?)\n\+\+\+\n(.*)", text, re.S)
    if not match:
        return ["Front matter must start the file and be wrapped in +++ lines."]

    issues: list[str] = []
    front_matter_text, body = match.groups()
    try:
        front_matter = tomllib.loads(front_matter_text)
    except tomllib.TOMLDecodeError as exc:
        return [f"Front matter is not valid TOML: {exc}"]

    for key in REQUIRED_KEYS:
        if key not in front_matter:
            issues.append(f"Front matter is missing '{key}'.")
    if "technical_title" not in front_matter:
        issues.append("Front matter is missing 'technical_title' (used as the folder name).")
    if not front_matter.get("recipeYield"):
        issues.append("recipeYield is empty.")
    for category in front_matter.get("categories", []):
        if category not in ALLOWED_CATEGORIES:
            issues.append(f"Category '{category}' is not in the allowed list.")
    for tag in front_matter.get("tags", []):
        if tag != tag.lower() or " " in tag:
            issues.append(f"Tag '{tag}' should be lowercase with hyphens.")
    ingredients = front_matter.get("ingredients", [])
    if ingredients != sorted(ingredients, key=str.lower):
        issues.append("Front matter ingredients are not alphabetical.")
    if any(item != item.lower() or re.search(r"\d", item) for item in ingredients):
        issues.append("Front matter ingredients must be lowercase names without amounts.")

    headings = re.findall(r"^## (.+)$", body, re.M)
    if headings and headings[0].strip() != front_matter.get("title"):
        issues.append("The first '## ' heading must match the title.")
    if not headings or headings[-1].strip() != "At a glance":
        issues.append("The last section must be '## At a glance'.")
    steps = [int(n) for n in re.findall(r"^#### Step (\d+)", body, re.M)]
    if steps != list(range(1, len(steps) + 1)):
        issues.append(f"Steps must be numbered 1, 2, 3... through the whole recipe (found {steps}).")

    for pattern, description in FORBIDDEN_PATTERNS:
        if re.search(pattern, text, re.M):
            issues.append(f"Found {description}.")

    blocks = _FLOW_BLOCK.findall(body)
    if not blocks:
        issues.append("Missing the recipe-flow table in '## At a glance'.")
    elif not body.rstrip().endswith("{{< /recipe-flow >}}"):
        issues.append("The recipe-flow table must be the very last thing in the file.")
    for number, block in enumerate(blocks, start=1):
        issues.extend(_check_flow_table(block, number))

    return issues


__all__ = ["validate_recipe"]
