"""Load the recipe-writing rules (AGENTS.md) from the recipe repository."""
from __future__ import annotations

import os
import time
from pathlib import Path

from .config import get_github_repo
from .logging_config import get_logger

logger = get_logger(__name__)

RULES_PATH = os.getenv("RECIPE_RULES_PATH", "AGENTS.md")
_BUNDLED_RULES = Path(__file__).with_name("recipe_rules.md")
_CACHE_SECONDS = 600
_cache: tuple[float, str] | None = None


def _fetch_rules_from_github() -> str:
    repo = get_github_repo()
    contents = repo.get_contents(RULES_PATH, ref=repo.default_branch)
    return contents.decoded_content.decode("utf-8")


def get_recipe_rules() -> str:
    """Return the current recipe rules, preferring the copy in the recipe repository.

    Falls back to the bundled snapshot (recipe_app/recipe_rules.md) when GitHub is
    unreachable or the file does not exist yet.
    """
    global _cache
    if _cache and time.monotonic() - _cache[0] < _CACHE_SECONDS:
        return _cache[1]

    try:
        rules = _fetch_rules_from_github()
        logger.info("Loaded recipe rules from GitHub (%s)", RULES_PATH)
    except Exception as exc:  # noqa: BLE001 - any failure falls back to the snapshot
        logger.warning("Could not load %s from GitHub, using bundled rules: %s", RULES_PATH, exc)
        rules = _BUNDLED_RULES.read_text(encoding="utf-8")

    _cache = (time.monotonic(), rules)
    return rules


__all__ = ["get_recipe_rules", "RULES_PATH"]
