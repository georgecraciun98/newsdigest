from __future__ import annotations

from collections import OrderedDict
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit, urlunsplit

from newsdigest.models import Article


def build_digest(
    articles: list[Article],
    *,
    hours: int,
    max_per_feed: int,
    include: list[str] | None = None,
    exclude: list[str] | None = None,
    now: datetime | None = None,
) -> OrderedDict[str, list[Article]]:
    """Filter, de-duplicate and group articles by category, newest first.

    Articles without a date are kept, since many feeds omit it; they sort after dated ones.
    """
    now = now or datetime.now(timezone.utc)
    cutoff = now - timedelta(hours=hours)

    kept = [
        a
        for a in articles
        if (a.published is None or a.published >= cutoff) and _matches(a, include, exclude)
    ]
    kept = dedupe(kept)
    kept.sort(key=_sort_key)

    per_feed: dict[str, int] = {}
    grouped: dict[str, list[Article]] = {}
    for article in kept:
        if per_feed.get(article.source, 0) >= max_per_feed:
            continue
        per_feed[article.source] = per_feed.get(article.source, 0) + 1
        grouped.setdefault(article.category, []).append(article)

    return OrderedDict(sorted(grouped.items(), key=lambda item: item[0].lower()))


def dedupe(articles: list[Article]) -> list[Article]:
    """Drop repeats of the same story, matched by normalized link or by title."""
    seen_links: set[str] = set()
    seen_titles: set[str] = set()
    unique = []
    for article in articles:
        link = normalize_url(article.link)
        title = article.title.casefold()
        if link in seen_links or title in seen_titles:
            continue
        seen_links.add(link)
        seen_titles.add(title)
        unique.append(article)
    return unique


def normalize_url(url: str) -> str:
    """Compare URLs without scheme, 'www.', query string, fragment or trailing slash."""
    parts = urlsplit(url.strip())
    host = parts.netloc.lower().removeprefix("www.")
    path = parts.path.rstrip("/")
    return urlunsplit(("", host, path, "", ""))


def _matches(article: Article, include: list[str] | None, exclude: list[str] | None) -> bool:
    text = f"{article.title} {article.summary}".casefold()
    if exclude and any(word.casefold() in text for word in exclude):
        return False
    if include:
        return any(word.casefold() in text for word in include)
    return True


def _sort_key(article: Article):
    if article.published is None:
        return (1, 0.0)
    return (0, -article.published.timestamp())
