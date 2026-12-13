import pytest

from newsdigest.config import ConfigError, load_config


def write(tmp_path, text):
    path = tmp_path / "config.yaml"
    path.write_text(text, encoding="utf-8")
    return path


def test_loads_feeds_and_defaults(tmp_path):
    path = write(
        tmp_path,
        """
feeds:
  - name: HN
    url: https://hnrss.org/frontpage
    category: Tech
  - url: https://example.com/rss
filters:
  exclude: [ad]
""",
    )
    config = load_config(path)
    assert config.hours == 24
    assert config.max_per_feed == 10
    assert config.feeds[0].name == "HN"
    assert config.feeds[1].name == "https://example.com/rss"
    assert config.feeds[1].category == "General"
    assert config.exclude == ["ad"]
    assert config.include == []


def test_missing_file(tmp_path):
    with pytest.raises(ConfigError, match="not found"):
        load_config(tmp_path / "nope.yaml")


def test_requires_feeds(tmp_path):
    with pytest.raises(ConfigError, match="at least one feed"):
        load_config(write(tmp_path, "hours: 12\n"))


def test_feed_needs_url(tmp_path):
    with pytest.raises(ConfigError, match="needs a 'url'"):
        load_config(write(tmp_path, "feeds:\n  - name: no url\n"))


@pytest.mark.parametrize("value", ["0", "-3", "abc", "true"])
def test_hours_must_be_positive_int(tmp_path, value):
    path = write(tmp_path, f"hours: {value}\nfeeds:\n  - url: https://x.com/rss\n")
    with pytest.raises(ConfigError, match="positive integer"):
        load_config(path)
