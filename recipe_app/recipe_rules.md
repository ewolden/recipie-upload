# AGENTS.md

Rules for anyone, human or AI, adding or editing recipes in this repository.

This is a [Hugo](https://gohugo.io/) site using the Stack theme (`themes/hugo-theme-stack`, a git submodule). It is published at https://food.ehw.no.

- Each recipe lives in `content/post/<folder>/index.md`, with its image in the same folder.
- Build with `hugo --quiet`. CI uses Hugo 0.146.7. Preview with `hugo server`.
- A build must finish without errors. The `recipe-flow` shortcode fails the build when its table is malformed.
- `gptprompt` is the prompt used to turn external recipes into this format. Keep it in sync with these rules.

## Recipe file structure

Every recipe follows this order:

1. Front matter (TOML, between `+++` lines)
2. `## <Title>`, which must match the front matter `title`
3. For each component, for example the cake and then its frosting:
   - `### Ingredients for <component>`, followed by the ingredient table
   - `### Method for <component>`, followed by `#### Step N` sections
4. `## Notes` (optional): storage, serving and tips. No colon in the heading.
5. `## At a glance`, followed by the `recipe-flow` table. This section is always last.

### Front matter

```toml
+++
author = "Eivind Halmøy Wolden"
title = "Banana Bread"
date = "2024-06-20"
description = "One sentence describing the dish."
tags = [
    "baking",
    "banana",
]
categories = [
    "Baking",
]
image = "image.jpg"
prepTime = "10 minutes"
cookTime = "1 hour"
chillTime = ""
restTime = ""
recipeYield = "1 loaf (10 slices)"
ingredients = [
    "baking soda",
    "bananas",
]
+++
```

- `author`: keep the existing author. Use `Eivind Halmøy Wolden` when it is missing.
- `title`: the dish name only. Leave out sales words such as *easy, quick, classic, homemade, instant, best, delicious, simple, tasty, authentic*.
  - When you change the title of an existing recipe, add `slug = "<old-slug>"` so the URL stays the same. The old slug is the title in kebab-case, or its folder under `public/p/`.
- `slug`: only needed to preserve an old URL.
- `technical_title`: optional. Keep it if it is present, because the import script uses it.
- `date`: `YYYY-MM-DD`. Never change the date of an existing recipe.
- `description`: one sentence with no sales pitch.
- `tags`: 3–7 tags, lowercase, with hyphens for multi-word tags (`comfort-food`, `make-ahead`).
  - Include the main ingredient or protein and the cuisine, for example `norwegian`, `thai`, `italian`.
- `categories`: one or more from this fixed list, spelled exactly like this:
  `Appetizer`, `Baking`, `Bread`, `Breakfast`, `Cake`, `Dessert`, `Dinner`, `Salad`, `Sauce`, `Side`, `Snack`.
  - Cuisines and proteins are tags, not categories.
- `image`: the file name of the image in the recipe folder. Use `""` only when there is no image yet.
- Times: always include all four keys: `prepTime`, `cookTime`, `chillTime`, `restTime`.
  - Write them as `"20 minutes"`, `"1 hour"`, `"1 hour 30 minutes"`, `"30-40 minutes"` or `"Overnight"`.
  - Use `""` when a time does not apply. Freezing and setting time count as `chillTime`. Do not add other time keys.
- `recipeYield`: always filled in, for example `"4 servings"`, `"12 rolls"` or `"1 loaf (10 slices)"`.
- `ingredients`: every ingredient in the recipe, in alphabetical order and lowercase.
  - Names only: no amounts and no preparation notes.
  - Leave out equipment such as baking paper or pans.

### Ingredient tables

```markdown
Ingredient | Quantity | How
---|---|---
Butter | 100 g | melted
Salt | to taste |
```

- List ingredients in the order they are used.
- Every ingredient mentioned in the method must be in a table, including salt, pepper, oil for frying and garnishes.
- Write ingredient names in sentence case (`Dark chocolate`) and keep preparation notes in **How**.
- **Quantity** is never empty. Use an amount, or `to taste`, `for frying`, `to serve` or `as needed`.
- If an ingredient is used in several steps of one component, list it once with the total amount and `divided` in **How**.
- Every component has its own table, even when it reuses an ingredient from another component.

### Method

- Use `#### Step N`, or `#### Step N – Short label` with an en dash. Do not use numbered lists for steps.
- Number steps from 1, continuously through the whole recipe, even across components. There is no `Step 0`.
- In every step, **bold each ingredient together with the amount used in that step**, for example `Melt **2 tbsp butter**`.
  - Repeat the amount even if it was given earlier.
  - For a divided ingredient, give the portion used in that step.
  - Seasonings without an amount are bolded alone: `Season with **salt** and **pepper**.`
  - Intermediate results, such as *the sauce*, *the dough* or *the chicken*, are not bolded.
- Do not bold temperatures, times or dimensions. Write them plainly: `Bake at 180°C for 25 minutes.`
- Be concise and use the imperative: one action per sentence and no chit-chat.
- Put make-ahead notes, storage and serving suggestions in `## Notes`, not in the steps.

## Units and formatting

Use Norwegian kitchen units.

| Measure | Allowed | Never use |
|---|---|---|
| Weight | `g`, `kg` | oz, lb, pounds, ounces |
| Volume | `ml`, `dl`, `l`, `tbsp`, `tsp`, `pinch`, `cup` | fl oz, pint, quart, stick, `Tbsp`, `tbps`, `T` |
| Temperature | `°C`, written as `180°C` or `180°C (160°C fan)` | °F, gas mark |
| Length | `cm`, `mm`, written as `20x30 cm` | inches, `"` |

- Conversions:
  - oz to grams: round to the nearest 10 g.
  - lb to g/kg: 1 lb = 450 g.
  - US pint ≈ 4.7 dl: round sensibly.
  - °F to °C: round to the nearest 5°C.
  - Inches to cm: round to a whole number.
- Cups are allowed. For baking, add the weight in parentheses when it is known: `1 1/2 cups (205 g)`.
- Put a space between number and unit (`200 g`, `1.5 dl`, `2 tbsp`), except for temperatures (`180°C`).
- Use a decimal point (`1.5 dl`), never a comma. For spoons and cups, write fractions in ASCII (`1/2 tsp`, `1 1/2 cups`), not `½`.
- Use a plain hyphen for ranges: `30-40 minutes`, `2-3 tbsp`.
- Write `salt`, not *kosher salt* or *cooking salt*. Use generic names unless a specific product matters.
- Write in English.

## At a glance (`recipe-flow` table)

Every recipe ends with a tabular overview in the "Cooking for Engineers" style.

- Ingredients are rows in order of use.
- Each step is a cell to the right that spans the rows it combines.
- Later steps sit further right and span earlier steps.

The shortcode lives in `layouts/shortcodes/recipe-flow.html`, and its styling in `assets/scss/custom.scss`.

```markdown
## At a glance

{{< recipe-flow >}}
before:
  - Preheat the oven to 175°C, butter a loaf pan
ingredients:
  - 2-3 ripe bananas
  - 1/3 cup (75 g) butter, melted
  - 1/2 tsp baking soda
  - 1 pinch salt
  - 3/4 cup (150 g) sugar
  - 1 egg, beaten
  - 1 tsp vanilla extract
  - 1 1/2 cups (205 g) flour
steps:
  - [1, 1, "mash"]
  - [1, 2, "stir"]
  - [1, 7, "mix in"]
  - [1, 8, "mix"]
  - [1, 8, "bake 175°C, 55-65 min"]
after:
  - Cool in pan, then on a rack
{{< /recipe-flow >}}
```

The shortcode body is YAML:

- `ingredients` (required): one row per ingredient, written as `amount + ingredient[, short prep]`. Use the same amounts as the ingredient tables.
  - Seasonings to taste go in as `salt, pepper`.
  - Several tiny items used together may share a row, for example `1 tsp each cumin, paprika`.
- `steps` (required): `[firstRow, lastRow, "short verb"]`.
  - Rows are 1-based ingredient row numbers, and `lastRow` is inclusive.
  - List a step after every step it builds on.
  - Two ranges must either nest or not overlap. Equal ranges are fine, and the later one sits to the right.
  - Columns and blank cells are computed automatically.
- `before` / `after` (optional): full-width rows for actions that do not involve an ingredient row, such as preheating, lining a pan or serving.
- `title` (optional): a caption. Use it when a recipe needs more than one table.

Style rules:

- Keep step texts short: 1-4 words plus time or temperature, for example `"simmer 30 min"` or `"bake 180°C, 25 min"`.
- Always put step texts in double quotes.
- Quote any ingredient line that contains `: ` or starts with a YAML special character.
- Prefer one table per recipe, with components joining in the final steps. Use separate tables with a `title` only for components that are never combined.
- Aim for at most about 7 step columns. Merge minor actions, such as combining chop and add into `"add"`.
- The rows must match the ingredient tables. Every ingredient appears in exactly one row, except that something used in two separate components gets one row per use.

## Images

- Put the image in the recipe folder as `image.jpg`, or keep the existing file name, and set `image = "<file name>"`.
- Images are square (1024x1024) hand-drawn illustrations of the finished dish, not photos. Keep the house style:
  - bold black ink outlines with warm marker and colored-pencil shading
  - a warm cream, paper-textured background with loose decorative swirl strokes
  - a slight three-quarter top view with the dish centred
  - no text and no people
- Save as JPEG at quality 85, which gives files of roughly 300-400 KB.

## Checklist before committing

- [ ] `hugo --quiet` builds without errors.
- [ ] No `oz`, `lb`, `°F`, `inch`, `pint`, `quart`, `Tbsp`, `tbps`, `kosher` or `½`-style fractions remain.
- [ ] Every step bolds each ingredient together with its amount.
- [ ] The front matter `ingredients` list is alphabetical, has no amounts and matches the tables.
- [ ] Categories come from the fixed list, and all four time keys and `recipeYield` are present.
- [ ] `## At a glance` with `recipe-flow` is the last section.
