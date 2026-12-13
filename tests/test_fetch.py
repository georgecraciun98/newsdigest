from datetime import datetime, timezone
from pathlib import Path

from newsdigest.fetch import clean_text, parse_feed, shorten
from newsdigest.models import Feed

FIXTURES = Path(__file__).parent / "fixtures"


def test_parse_rss_normalizes_entries():
    feed = Feed(name="Sample", url="https://example.com/rss", category="Tech")
    articles = parse_feed((FIXTURES / "sample_rss.xml").read_bytes(), feed)

    titles = [a.title for a in articles]
    assert titles == ["Python 3.14 released", "Old news", "No date here"]  # untitled entry dropped

    first = articles[0]
    assert first.source == "Sample"
    assert first.category == "Tech"
    assert first.published == datetime(2026, 12, 13, 10, 0, tzinfo=timezone.utc)
    assert first.summary == "The new release brings faster startup & more."
    assert articles[2].published is None


def test_parse_atom():
    feed = Feed(name="Atom", url="https://example.org/atom")
    [article] = parse_feed((FIXTURES / "sample_atom.xml").read_bytes(), feed)
    assert article.title == "Rust 2.0 announced"
    assert article.link == "https://www.example.org/rust-2/"
    assert article.category == "General"
    assert article.published == datetime(2026, 12, 13, 8, 30, tzinfo=timezone.utc)


def test_clean_text_strips_tags_and_entities():
    assert clean_text("<p>Hello&nbsp; <b>world</b></p>") == "Hello world"


def test_shorten_cuts_on_word_boundary():
    assert shorten("one two three four", 9) == "one two…"
    assert shorten("short", 10) == "short"
