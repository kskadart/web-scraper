"""Data models for scraped content."""

import json
import logging
from pathlib import Path

from pydantic import BaseModel, computed_field

logger = logging.getLogger(__name__)


class Page(BaseModel):
    """A single scraped page."""

    url: str
    title: str
    markdown: str
    word_count: int
    depth: int


class Corpus(BaseModel):
    """Collection of scraped pages."""

    pages: list[Page] = []

    @computed_field  # type: ignore[prop-decorator]
    @property
    def total_words(self) -> int:
        return sum(page.word_count for page in self.pages)

    def to_dict(self) -> dict:
        """Serialize corpus with metadata for JSON export."""
        return {
            "pages": [page.model_dump() for page in self.pages],
            "metadata": {
                "total_pages": len(self.pages),
                "total_words": self.total_words,
            },
        }

    def save(self, path: Path) -> None:
        """Save corpus to JSON file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), indent=2, ensure_ascii=False))
        logger.info(
            "Saved %d pages (%d words) -> %s",
            len(self.pages),
            self.total_words,
            path,
        )
