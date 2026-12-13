from collections import OrderedDict
from datetime import datetime, timezone
from pathlib import Path

from newsdigest import cli
from newsdigest.models import Article
from newsdigest.render import render_html, render_markdown

NOW = datetime(2026, 12, 13, 12, 0, tzinfo=timezone.utc)
FIXTURES = Path(__file__).parent / "fixtures"


def sample_digest():
    a = Article(
        "A <b>[big]</b> story",
        "https://a.com/1?x=1&y=2",
        "Src",
        "Tech",
        datetime(2026, 12, 13, 9, 5, tzinfo=timezone.utc),
        "Summary text",
    )
    return OrderedDict([("Tech", [a])])


def test_markdown_output():
    text = render_markdown(sample_digest(), NOW)
    assert text.startswith("# News Digest — 2026-12-13")
    assert "## Tech" in text
    assert r"- [A <b>\[big\]</b> story](https://a.com/1?x=1&y=2) — *Src* · 13 Dec 09:05 UTC" in text
    assert "  Summary text" in text


def test_html_output_is_escaped():
    text = render_html(sample_digest(), NOW)
    assert "&lt;b&gt;[big]&lt;/b&gt;" in text
    assert 'href="https://a.com/1?x=1&amp;y=2"' in text
    assert "<b>" not in text.split("<body>")[1]


def test_empty_digest():
    assert "_No new articles._" in render_markdown({}, NOW)
    assert "No new articles." in render_html({}, NOW)


def test_cli_end_to_end_without_network(tmp_path, monkeypatch, capsys):
    config = tmp_path / "config.yaml"
    config.write_text(
        "hours: 100000\nfeeds:\n"
        "  - name: Good\n    url: https://good.example/rss\n    category: Tech\n"
        "  - name: Broken\n    url: https://broken.example/rss\n",
        encoding="utf-8",
    )

    def fake_download(url, timeout=15.0):
        if "broken" in url:
            raise OSError("connection refused")
        return (FIXTURES / "sample_rss.xml").read_bytes()

    monkeypatch.setattr(cli, "download", fake_download)
    out = tmp_path / "digest.html"
    code = cli.main(["-c", str(config), "-f", "html", "-o", str(out)])

    assert code == 0
    html = out.read_text(encoding="utf-8")
    assert "Python 3.14 released" in html
    err = capsys.readouterr().err
    assert "skipped Broken" in err
    assert "wrote 3 articles" in err


def test_cli_reports_config_errors(tmp_path, capsys):
    code = cli.main(["-c", str(tmp_path / "missing.yaml")])
    assert code == 2
    assert "config file not found" in capsys.readouterr().err
