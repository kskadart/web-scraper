"""Entry point: python -m src"""

import asyncio
import logging
from pathlib import Path

from src.config import load_config
from src.scraper import scrape

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)


async def run() -> None:
    project_root = Path(__file__).parent.parent
    config_path = project_root / "config" / "scraper_config.yaml"

    config = load_config(config_path)
    corpus = await scrape(config)

    output_path = project_root / config.settings.output
    corpus.save(output_path)

    print(f"\nDone! {len(corpus.pages)} pages, {corpus.total_words} words total.")
    for page in corpus.pages:
        print(f"  [{page.depth}] {page.title[:70]} ({page.word_count} words)")


def main() -> None:
    asyncio.run(run())


if __name__ == "__main__":
    main()
