from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

from newsdigest import __version__
from newsdigest.config import ConfigError, load_config
from newsdigest.digest import build_digest
from newsdigest.fetch import download, parse_feed
from newsdigest.render import render_html, render_markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="newsdigest", description="Collect RSS/Atom feeds into one digest."
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("-c", "--config", default="config.yaml", help="path to the config file")
    parser.add_argument("-f", "--format", choices=["md", "html"], default="md")
    parser.add_argument("-o", "--output", help="write to this file instead of stdout")
    parser.add_argument("--hours", type=int, help="override the config's time window")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        config = load_config(args.config)
    except ConfigError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    articles = []
    for feed in config.feeds:
        try:
            articles.extend(parse_feed(download(feed.url), feed))
        except Exception as exc:  # one broken feed must not stop the digest
            print(f"warning: skipped {feed.name}: {exc}", file=sys.stderr)

    digest = build_digest(
        articles,
        hours=args.hours or config.hours,
        max_per_feed=config.max_per_feed,
        include=config.include,
        exclude=config.exclude,
    )
    now = datetime.now(timezone.utc)
    text = render_html(digest, now) if args.format == "html" else render_markdown(digest, now)

    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
        total = sum(len(v) for v in digest.values())
        print(f"wrote {total} articles to {args.output}", file=sys.stderr)
    else:
        sys.stdout.write(text)
    return 0
