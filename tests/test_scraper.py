"""Tests for scraper helpers (no network calls)."""

from src.scraper import _build_deep_strategy


def test_build_deep_strategy_depth_zero():
    result = _build_deep_strategy(patterns=[], max_depth=0, max_pages=10)
    assert result is None


def test_build_deep_strategy_negative_depth():
    result = _build_deep_strategy(patterns=[], max_depth=-1, max_pages=10)
    assert result is None


def test_build_deep_strategy_with_patterns():
    result = _build_deep_strategy(
        patterns=["*/docs/*", "*/tutorial/*"],
        max_depth=2,
        max_pages=5,
    )
    assert result is not None
    assert result.max_depth == 2
    assert result.max_pages == 5
    assert result.filter_chain is not None


def test_build_deep_strategy_without_patterns():
    result = _build_deep_strategy(
        patterns=[],
        max_depth=1,
        max_pages=10,
    )
    assert result is not None
    assert result.max_depth == 1
    assert result.max_pages == 10
    assert result.filter_chain is None
