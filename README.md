# Simple Web Scraper

A configurable web scraper that converts pages to clean Markdown, designed for building RAG corpora. Point it at any set of URLs and get structured JSON output.

## Tech Stack

- **[Crawl4AI](https://github.com/unclecode/crawl4ai)** — headless browser crawling with Markdown extraction
- **Python 3.13+**
- **Pydantic** — typed config validation
- **pytest** — testing

## Quick Start

```bash
# Clone & install
git clone <repository-url>
cd simple-web-scraper
uv venv && source .venv/bin/activate
uv sync

# Set up config
cp config/scraper_config.example.yaml config/scraper_config.yaml
# Edit config/scraper_config.yaml with your target URLs

# Run
uv run python -m src
```

Output is saved to `output/corpus.json`.

## Config Reference

```yaml
pages:
  # Seed-only page (no deep crawl)
  - url: "https://example.com/article"

  # Hub page — follow nested links
  - url: "https://docs.python.org/3/tutorial/index.html"
    max_depth: 1            # Follow links 1 level deep
    max_pages: 5            # Cap at 5 nested pages
    patterns: ["*/tutorial/*"]  # Only follow links matching these globs

settings:
  max_depth: 0              # Global default: seed pages only
  max_pages: 10             # Global default: max pages per seed
  output: "output/corpus.json"
```

Per-page `max_depth` / `max_pages` override global `settings`.

## Testing

```bash
uv run pytest
```
