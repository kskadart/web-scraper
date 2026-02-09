"""Tests for data models."""

import json

from src.models import Corpus, Page


def _make_page(**overrides) -> Page:
    defaults = {
        "url": "https://example.com",
        "title": "Example",
        "markdown": "hello world foo bar baz",
        "word_count": 5,
        "depth": 0,
    }
    return Page(**(defaults | overrides))


def test_page_model_dump():
    page = _make_page()
    d = page.model_dump()
    assert d["url"] == "https://example.com"
    assert d["title"] == "Example"
    assert d["word_count"] == 5
    assert d["depth"] == 0
    assert d["markdown"] == "hello world foo bar baz"


def test_corpus_total_words():
    corpus = Corpus(
        pages=[
            _make_page(word_count=100),
            _make_page(word_count=200),
            _make_page(word_count=50),
        ]
    )
    assert corpus.total_words == 350


def test_corpus_empty():
    corpus = Corpus()
    assert corpus.total_words == 0
    assert len(corpus.pages) == 0
    d = corpus.to_dict()
    assert d["metadata"]["total_pages"] == 0
    assert d["metadata"]["total_words"] == 0


def test_corpus_save(tmp_path):
    corpus = Corpus(
        pages=[
            _make_page(word_count=42),
        ]
    )
    out = tmp_path / "sub" / "corpus.json"
    corpus.save(out)

    assert out.exists()
    data = json.loads(out.read_text())
    assert data["metadata"]["total_pages"] == 1
    assert data["metadata"]["total_words"] == 42
    assert data["pages"][0]["url"] == "https://example.com"
