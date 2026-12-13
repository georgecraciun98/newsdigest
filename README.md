# newsdigest

Collect your favourite RSS/Atom feeds into one clean daily digest, as Markdown or a
self-contained HTML page.

- Reads a list of feeds from a YAML config
- Keeps only recent articles (last N hours), newest first
- Removes duplicates (same link or same title across feeds)
- Optional keyword include/exclude filters
- Groups articles by category, limits articles per feed
- One broken feed never stops the digest; it is reported and skipped

## Install

```bash
git clone https://github.com/<your-user>/newsdigest.git
cd newsdigest
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Usage

```bash
cp config.example.yaml config.yaml   # then edit the feeds
newsdigest                           # Markdown to stdout
newsdigest -f html -o digest.html    # HTML page
newsdigest --hours 6 -o digest.md    # override the time window
python -m newsdigest --help
```

## Config

```yaml
hours: 24
max_per_feed: 8
feeds:
  - name: Hacker News
    url: https://hnrss.org/frontpage
    category: Tech
filters:
  include: []
  exclude: [sponsored]
```

`name` and `category` are optional (they default to the URL and `General`).

## Project layout

```
src/newsdigest/
  config.py   load and validate the YAML config
  fetch.py    download feeds and parse RSS/Atom into Article objects
  digest.py   time window, filters, de-duplication, grouping
  render.py   Markdown and HTML output
  cli.py      command-line entry point
tests/        pytest suite using local XML fixtures (no network needed)
```

## Development

```bash
pytest
ruff check . && ruff format --check .
```

## License

MIT
