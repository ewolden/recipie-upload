"""Discover the OpenAI models available to the account and rank them."""
from __future__ import annotations

import re
from typing import Iterable

from openai import OpenAI  # type: ignore

from .logging_config import get_logger

logger = get_logger(__name__)

_DATED_SNAPSHOT = re.compile(r"-\d{4}-\d{2}-\d{2}$")
_TEXT_MODEL = re.compile(r"^gpt-(\d+(?:\.\d+)?)(?:-([a-z]+))?$")
_IMAGE_MODEL = re.compile(r"^gpt-image-(\d+(?:\.\d+)?)(?:-([a-z]+))?$")

# Higher is better. Unknown tiers rank lowest but are still offered.
_TEXT_TIERS = {
    "astra": 4,
    "pro": 4,
    "sol": 3,
    None: 3,
    "terra": 2,
    "mini": 2,
    "luna": 1,
    "nano": 1,
}
# Specialised variants that are not general-purpose text models.
_TEXT_EXCLUDED_TIERS = {"codex", "cyber", "healthcare", "search", "audio", "realtime", "transcribe", "tts"}
_IMAGE_TIERS = {"sunburst": 3, None: 2, "flare": 1, "mini": 0}


def _version_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def _rank(
    model_ids: Iterable[str],
    pattern: re.Pattern[str],
    tiers: dict[str | None, int],
    excluded_tiers: set[str] = frozenset(),
) -> list[str]:
    """Return matching model ids, best first: by tier, then by version."""
    ranked = []
    for model_id in set(model_ids):
        if _DATED_SNAPSHOT.search(model_id):
            continue
        match = pattern.match(model_id)
        if not match:
            continue
        version, tier = match.groups()
        if tier in excluded_tiers:
            continue
        ranked.append(((tiers.get(tier, -1), _version_key(version)), model_id))
    ranked.sort(reverse=True)
    return [model_id for _, model_id in ranked]


def rank_text_models(model_ids: Iterable[str]) -> list[str]:
    """Filter to general-purpose GPT text models, best first."""
    return _rank(model_ids, _TEXT_MODEL, _TEXT_TIERS, _TEXT_EXCLUDED_TIERS)


def rank_image_models(model_ids: Iterable[str]) -> list[str]:
    """Filter to GPT image models, best first."""
    return _rank(model_ids, _IMAGE_MODEL, _IMAGE_TIERS)


def _list_model_ids(client: OpenAI) -> list[str]:
    model_ids = [model.id for model in client.models.list()]
    logger.info("Fetched %s models from OpenAI", len(model_ids))
    return model_ids


def list_text_models(client: OpenAI) -> list[str]:
    """Return the account's text models, best first."""
    return rank_text_models(_list_model_ids(client))


def list_image_models(client: OpenAI) -> list[str]:
    """Return the account's image models, best first."""
    return rank_image_models(_list_model_ids(client))


__all__ = [
    "list_image_models",
    "list_text_models",
    "rank_image_models",
    "rank_text_models",
]
