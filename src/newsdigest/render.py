from __future__ import annotations

import html
from collections.abc import Mapping
from datetime import datetime

from newsdigest.models import Article


def render_markdown(digest: Mapping[str, list[Article]], generated: datetime) -> str:
    lines = [f"# News Digest — {generated:%Y-%m-%d}", ""]
    if not digest:
        lines.append("_No new articles._")
        return "\n".join(lines) + "\n"

    for category, articles in digest.items():
        lines.append(f"## {category}")
        lines.append("")
        for a in articles:
            lines.append(f"- [{_md_escape(a.title)}]({a.link}) — *{a.source}*{_when(a)}")
            if a.summary:
                lines.append(f"  {a.summary}")
        lines.append("")
    return "\n".join(lines)


def render_html(digest: Mapping[str, list[Article]], generated: datetime) -> str:
    esc = html.escape
    parts = [
        "<!doctype html>",
        '<html lang="en"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>News Digest {generated:%Y-%m-%d}</title>",
        f"<style>{_CSS}</style></head><body>",
        f"<h1>News Digest <span>{generated:%Y-%m-%d}</span></h1>",
    ]
    if not digest:
        parts.append('<p class="empty">No new articles.</p>')
    for category, articles in digest.items():
        parts.append(f"<section><h2>{esc(category)}</h2><ul>")
        for a in articles:
            parts.append(
                f'<li><a href="{esc(a.link, quote=True)}">{esc(a.title)}</a>'
                f'<div class="meta">{esc(a.source)}{esc(_when(a))}</div>'
                + (f"<p>{esc(a.summary)}</p>" if a.summary else "")
                + "</li>"
            )
        parts.append("</ul></section>")
    parts.append("</body></html>")
    return "\n".join(parts) + "\n"


def _when(article: Article) -> str:
    if article.published is None:
        return ""
    return f" · {article.published:%d %b %H:%M} UTC"


def _md_escape(text: str) -> str:
    return text.replace("[", r"\[").replace("]", r"\]")


_CSS = """
body{font:16px/1.5 system-ui,sans-serif;max-width:760px;margin:2rem auto;padding:0 1rem;
color:#1f2328;background:#fff}
h1 span{color:#6e7781;font-weight:400}
h2{border-bottom:1px solid #d0d7de;padding-bottom:.3rem;margin-top:2rem}
ul{list-style:none;padding:0}li{margin:0 0 1rem}
a{color:#0969da;text-decoration:none;font-weight:600}a:hover{text-decoration:underline}
.meta{color:#6e7781;font-size:.85rem}p{margin:.25rem 0 0}
@media (prefers-color-scheme:dark){body{background:#0d1117;color:#e6edf3}
h2{border-color:#30363d}a{color:#58a6ff}}
""".strip()
