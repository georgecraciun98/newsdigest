from datetime import datetime, timedelta, timezone

from newsdigest.digest import build_digest, dedupe, normalize_url
from newsdigest.models import Article

NOW = datetime(2026, 12, 13, 12, 0, tzinfo=timezone.utc)


def art(title, link, source="A", category="Tech", hours_ago=1, summary=""):
    published = None if hours_ago is None else NOW - timedelta(hours=hours_ago)
    return Article(title, link, source, category, published, summary)


def test_drops_articles_older_than_window_but_keeps_undated():
    articles = [
        art("fresh", "https://a.com/1", hours_ago=2),
        art("stale", "https://a.com/2", hours_ago=30),
        art("undated", "https://a.com/3", hours_ago=None),
    ]
    digest = build_digest(articles, hours=24, max_per_feed=10, now=NOW)
    assert [a.title for a in digest["Tech"]] == ["fresh", "undated"]


def test_sorts_newest_first_and_groups_by_category():
    articles = [
        art("older", "https://a.com/1", hours_ago=5),
        art("newer", "https://a.com/2", hours_ago=1),
        art("world", "https://b.com/1", category="World", hours_ago=3),
    ]
    digest = build_digest(articles, hours=24, max_per_feed=10, now=NOW)
    assert list(digest) == ["Tech", "World"]
    assert [a.title for a in digest["Tech"]] == ["newer", "older"]


def test_limits_articles_per_feed():
    articles = [art(f"t{i}", f"https://a.com/{i}", hours_ago=i + 1) for i in range(5)]
    digest = build_digest(articles, hours=24, max_per_feed=2, now=NOW)
    assert [a.title for a in digest["Tech"]] == ["t0", "t1"]


def test_include_and_exclude_filters():
    articles = [
        art("Python news", "https://a.com/1"),
        art("Sponsored: buy now", "https://a.com/2"),
        art("Cooking tips", "https://a.com/3", summary="about python snakes"),
    ]
    digest = build_digest(
        articles, hours=24, max_per_feed=10, include=["python"], exclude=["sponsored"], now=NOW
    )
    assert [a.title for a in digest["Tech"]] == ["Python news", "Cooking tips"]


def test_dedupe_by_normalized_link_and_title():
    articles = [
        art("Story", "https://www.a.com/story/?utm=x"),
        art("Story (copy)", "http://a.com/story"),
        art("story", "https://c.com/other"),
    ]
    assert [a.title for a in dedupe(articles)] == ["Story"]


def test_normalize_url():
    assert normalize_url("https://www.Example.com/a/b/?q=1#top") == "//example.com/a/b"
