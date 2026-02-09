"""Typed configuration for the scraper."""

from pathlib import Path

import yaml
from pydantic import BaseModel


class SeedPage(BaseModel):
    """A single seed page to scrape."""

    url: str
    patterns: list[str] = []
    max_depth: int | None = None
    max_pages: int | None = None


class Settings(BaseModel):
    """Global scraper settings."""

    max_depth: int = 0
    max_pages: int = 10
    output: str = "output/corpus.json"


class ScraperConfig(BaseModel):
    """Top-level scraper configuration."""

    pages: list[SeedPage]
    settings: Settings = Settings()


def load_config(path: Path) -> ScraperConfig:
    """Load and validate scraper config from a YAML file.

    Args:
        path: Path to scraper_config.yaml.

    Returns:
        Validated ScraperConfig.
    """
    with open(path) as f:
        raw = yaml.safe_load(f)
    return ScraperConfig.model_validate(raw)
