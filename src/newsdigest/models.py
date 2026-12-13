from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Feed:
    """A feed to collect, as listed in the config file."""

    name: str
    url: str
    category: str = "General"


@dataclass(frozen=True)
class Article:
    """One entry taken from a feed, normalized across RSS and Atom."""

    title: str
    link: str
    source: str
    category: str
    published: datetime | None = None
    summary: str = ""
