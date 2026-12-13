"""Prompt templates shared across the application."""
from __future__ import annotations

import re

RECIPE_INSTRUCTIONS = (
    "You convert food recipes into Markdown files for a Hugo recipe site. "
    "Respond only with the finished index.md content in plain Markdown, "
    "without code fences or commentary."
)

RECIPE_PROMPT_TEMPLATE = """\
Convert the recipe below into an index.md file for the recipe repository. Follow the repository rules exactly; they are the single source of truth for structure, front matter, units, bolding of amounts in every step, and the final "## At a glance" recipe-flow table.

<rules>
{rules}
</rules>

Requirements specific to this conversion:
- Output the complete file: TOML front matter between +++ lines, then the Markdown body. Nothing else.
- author = "Eivind Halmøy Wolden"
- date = "{today}"
- image = "image.jpg"
- Add technical_title right after title: a short lowercase identifier of the dish with words separated by hyphens (for example "lemon-dill-salmon"). It becomes the folder name.
- Do not add a slug; this is a new recipe.
- Write in English and convert units as the rules require, even if the source uses other units.
- The file must end with the "## At a glance" section and its recipe-flow table.

Additional user instructions: {user_instructions}

Recipe text:
{recipe_text}
"""

IMAGE_PROMPT_TEMPLATE = (
    "Hand-drawn food illustration of {title}: {description}. "
    "Style: bold black ink outlines, warm marker and colored-pencil shading, slightly sketchy hand-made look, "
    "on a warm cream paper-textured background with loose decorative swirl strokes. "
    "Slight three-quarter top view, the dish centred in a square composition. "
    "No text and no people in the image. {extra_instructions}"
)

TECHNICAL_TITLE_PATTERN = re.compile(r'technical_title\s*=\s*"([^"]+)"')


__all__ = [
    "IMAGE_PROMPT_TEMPLATE",
    "RECIPE_INSTRUCTIONS",
    "RECIPE_PROMPT_TEMPLATE",
    "TECHNICAL_TITLE_PATTERN",
]
