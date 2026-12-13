"""Recipe formatting helpers backed by the OpenAI API."""
from __future__ import annotations

from datetime import datetime
import re
import time

from ..config import get_openai_client
from ..logging_config import get_logger
from ..models import RecipeConversionResult
from ..prompts import RECIPE_INSTRUCTIONS, RECIPE_PROMPT_TEMPLATE
from ..rules import get_recipe_rules
from ..utils import extract_technical_title, strip_markdown_fences

logger = get_logger(__name__)


def call_openai_for_recipe(prompt: str, model: str) -> str:
    """Send a prompt to OpenAI and return the formatted recipe text."""
    start_time = time.time()
    logger.info(
        "Sending prompt to OpenAI model %s - Length: %s characters", model, len(prompt)
    )

    client = get_openai_client()
    response = client.responses.create(
        model=model,
        input=prompt,
        instructions=RECIPE_INSTRUCTIONS,
    )

    elapsed_time = time.time() - start_time
    logger.info("Received response from OpenAI in %.2f seconds", elapsed_time)

    cleaned_response = strip_markdown_fences(response.output_text)
    logger.debug("Response after cleaning: First 100 chars: %s...", cleaned_response[:100])

    today_date = datetime.today().strftime("%Y-%m-%d")
    cleaned_response = re.sub(
        r'(?m)^(date\s*=\s*)"[^"]*"',
        f'\\1"{today_date}"',
        cleaned_response,
        count=1,
    )
    # The pull request always uploads the illustration as image.jpg.
    cleaned_response = re.sub(
        r'(?m)^(image\s*=\s*)"[^"]*"',
        '\\1"image.jpg"',
        cleaned_response,
        count=1,
    )

    return cleaned_response


def convert_recipe(
    recipe_text: str, user_instructions: str, model: str
) -> RecipeConversionResult:
    """Call OpenAI to format a recipe and extract its technical title."""
    logger.info(
        "Reformatting recipe with OpenAI. Text length: %s chars", len(recipe_text)
    )
    prompt = RECIPE_PROMPT_TEMPLATE.format(
        rules=get_recipe_rules(),
        today=datetime.today().strftime("%Y-%m-%d"),
        recipe_text=recipe_text,
        user_instructions=user_instructions or "",
    )

    formatted_recipe = call_openai_for_recipe(prompt, model)
    technical_title = extract_technical_title(formatted_recipe)
    return RecipeConversionResult(formatted_recipe, technical_title)


__all__ = ["call_openai_for_recipe", "convert_recipe"]
