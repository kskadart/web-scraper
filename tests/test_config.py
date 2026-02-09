"""Tests for config loading and validation."""

from pathlib import Path

from src.config import ScraperConfig, Settings, load_config

EXAMPLE_CONFIG = Path(__file__).parent.parent / "config" / "scraper_config.example.yaml"


def test_load_config_from_example():
    config = load_config(EXAMPLE_CONFIG)
    assert isinstance(config, ScraperConfig)
    assert len(config.pages) > 0


def test_config_defaults():
    config = ScraperConfig(pages=[{"url": "https://example.com"}])
    assert config.settings.max_depth == 0
    assert config.settings.max_pages == 10
    assert config.settings.output == "output/corpus.json"


def test_config_per_page_overrides():
    config = ScraperConfig(
        pages=[
            {"url": "https://a.com", "max_depth": 2, "max_pages": 5},
            {"url": "https://b.com"},
        ],
        settings={"max_depth": 0, "max_pages": 10},
    )
    page_a = config.pages[0]
    page_b = config.pages[1]

    assert page_a.max_depth == 2
    assert page_a.max_pages == 5
    assert page_b.max_depth is None
    assert page_b.max_pages is None


def test_settings_custom_values():
    settings = Settings(max_depth=3, max_pages=50, output="custom/path.json")
    assert settings.max_depth == 3
    assert settings.max_pages == 50
    assert settings.output == "custom/path.json"
