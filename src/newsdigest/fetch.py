from __future__ import annotations

import html
import re
import urllib.request
from datetime import datetime, timezone

import feedparser

from newsdigest.models import Article, Feed

USER_AGENT = "newsdigest/0.1 (+https://github.com/)"
_TAG_RE = re.compile(r"<[^>]+>")
_SPACE_RE = re.compile(r"\s+")


def download(url: str, timeout: float = 15.0) -> bytes:
    """Fetch a feed's raw bytes. Kept separate from parsing so tests need no network."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def parse_feed(content: bytes | str, feed: Feed) -> list[Article]:
    """Turn raw RSS or Atom content into articles tagged with the feed's name and category."""
    parsed = feedparser.parse(content)
    articles = []
    for entry in parsed.entries:
        title = clean_text(entry.get("title", ""))
        link = entry.get("link", "")
        if not title or not link:
            continue
        articles.append(
            Article(
                title=title,
                link=link,
                source=feed.name,
                category=feed.category,
                published=_entry_time(entry),
                summary=shorten(clean_text(entry.get("summary", "")), 240),
            )
        )
    return articles


def clean_text(text: str) -> str:
    """Strip HTML tags and entities and collapse whitespace."""
    text = _TAG_RE.sub(" ", text)
    text = html.unescape(text)
    return _SPACE_RE.sub(" ", text).strip()


def shorten(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0]
    return cut.rstrip(".,;:") + "…"


def _entry_time(entry) -> datetime | None:
    # feedparser exposes published/updated as UTC struct_time when it can parse them.
    for key in ("published_parsed", "updated_parsed"):
        value = entry.get(key)
        if value:
            return datetime(*value[:6], tzinfo=timezone.utc)
    return None
