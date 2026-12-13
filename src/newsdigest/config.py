from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

from newsdigest.models import Feed


class ConfigError(ValueError):
    """Raised when the config file is missing required values or is malformed."""


@dataclass
class Config:
    feeds: list[Feed]
    hours: int = 24
    max_per_feed: int = 10
    include: list[str] = field(default_factory=list)
    exclude: list[str] = field(default_factory=list)


def load_config(path: str | Path) -> Config:
    path = Path(path)
    if not path.exists():
        raise ConfigError(f"config file not found: {path}")

    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise ConfigError("config must be a mapping at the top level")

    raw_feeds = data.get("feeds")
    if not raw_feeds:
        raise ConfigError("config must list at least one feed under 'feeds'")

    feeds = []
    for i, item in enumerate(raw_feeds):
        if not isinstance(item, dict) or not item.get("url"):
            raise ConfigError(f"feed #{i + 1} needs a 'url'")
        feeds.append(
            Feed(
                name=str(item.get("name") or item["url"]),
                url=str(item["url"]),
                category=str(item.get("category") or "General"),
            )
        )

    hours = _positive_int(data, "hours", 24)
    max_per_feed = _positive_int(data, "max_per_feed", 10)

    filters = data.get("filters") or {}
    return Config(
        feeds=feeds,
        hours=hours,
        max_per_feed=max_per_feed,
        include=[str(k) for k in filters.get("include") or []],
        exclude=[str(k) for k in filters.get("exclude") or []],
    )


def _positive_int(data: dict, key: str, default: int) -> int:
    value = data.get(key, default)
    if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
        raise ConfigError(f"'{key}' must be a positive integer")
    return value
