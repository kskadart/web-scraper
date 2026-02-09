"""Web scraping logic using Crawl4AI."""

import logging

from crawl4ai import AsyncWebCrawler, BrowserConfig, CacheMode, CrawlerRunConfig
from crawl4ai.content_filter_strategy import PruningContentFilter
from crawl4ai.deep_crawling import BFSDeepCrawlStrategy
from crawl4ai.deep_crawling.filters import FilterChain, URLPatternFilter
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator

from src.config import ScraperConfig, SeedPage
from src.models import Corpus, Page

logger = logging.getLogger(__name__)


def _build_deep_strategy(
    patterns: list[str],
    max_depth: int,
    max_pages: int,
) -> BFSDeepCrawlStrategy | None:
    """Build BFS deep crawl strategy if depth > 0."""
    if max_depth <= 0:
        return None

    filter_chain = (
        FilterChain([URLPatternFilter(patterns=patterns)]) if patterns else None
    )
    return BFSDeepCrawlStrategy(
        max_depth=max_depth,
        include_external=False,
        max_pages=max_pages,
        filter_chain=filter_chain,
    )


def _build_run_config(
    seed: SeedPage,
    global_max_depth: int,
    global_max_pages: int,
    md_generator: DefaultMarkdownGenerator,
) -> CrawlerRunConfig:
    """Build CrawlerRunConfig for a single seed page."""
    max_depth = seed.max_depth if seed.max_depth is not None else global_max_depth
    max_pages = seed.max_pages if seed.max_pages is not None else global_max_pages
    deep_strategy = _build_deep_strategy(seed.patterns, max_depth, max_pages)

    return CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        markdown_generator=md_generator,
        deep_crawl_strategy=deep_strategy,
        word_count_threshold=50,
        excluded_tags=["nav", "footer", "header", "aside"],
        remove_overlay_elements=True,
        page_timeout=60000,
        wait_for="css:article,main,[role='main'],.post-content",
        delay_before_return_html=3.0,
    )


async def scrape(config: ScraperConfig) -> Corpus:
    """Crawl seed pages and nested links, return clean markdown corpus.

    Args:
        config: Validated scraper configuration.

    Returns:
        Corpus with all scraped pages.
    """
    global_max_depth = config.settings.max_depth
    global_max_pages = config.settings.max_pages

    browser_config = BrowserConfig(headless=True, verbose=False)
    md_generator = DefaultMarkdownGenerator(
        content_filter=PruningContentFilter(
            threshold=0.4,
            threshold_type="fixed",
            min_word_threshold=30,
        ),
    )

    corpus = Corpus()
    seen_urls: set[str] = set()

    async with AsyncWebCrawler(config=browser_config) as crawler:
        for seed in config.pages:
            max_depth = (
                seed.max_depth if seed.max_depth is not None else global_max_depth
            )
            max_pages = (
                seed.max_pages if seed.max_pages is not None else global_max_pages
            )

            run_config = _build_run_config(
                seed, global_max_depth, global_max_pages, md_generator
            )

            logger.info(
                "Crawling: %s (depth=%d, max_pages=%d)",
                seed.url,
                max_depth,
                max_pages,
            )
            results = await crawler.arun(url=seed.url, config=run_config)

            if not isinstance(results, list):
                results = [results]

            for result in results:
                if not result.success or result.url in seen_urls:
                    continue
                seen_urls.add(result.url)

                markdown = (
                    result.markdown.fit_markdown or result.markdown.raw_markdown
                )
                if not markdown or len(markdown.split()) < 30:
                    continue

                page = Page(
                    url=result.url,
                    title=result.metadata.get("title", "Untitled"),
                    markdown=markdown,
                    word_count=len(markdown.split()),
                    depth=result.metadata.get("depth", 0),
                )
                corpus.pages.append(page)
                logger.info(
                    "  + %s (%d words)", page.title[:60], page.word_count
                )

    return corpus
