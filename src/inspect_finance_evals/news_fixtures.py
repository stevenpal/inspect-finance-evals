"""Offline loading and validation for frozen Milestone 4E news fixtures."""

from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Any


DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "news_articles"
MANIFEST_FILENAME = "manifest.json"
EVIDENCE_MARKER_RE = re.compile(r"^\[(?P<number>[1-9]\d*)\] ")
EXPECTED_TICKERS = ("AAPL", "GOOGL", "MSFT")


def content_digest(content: bytes) -> str:
    """Return the locked SHA-256 identity used by the fixture manifest."""
    return sha256(content).hexdigest()


def parse_evidence_units(source: str) -> dict[int, str]:
    """Parse ordered evidence units from a rendered frozen article."""
    units: dict[int, str] = {}
    for block in source.split("\n\n"):
        lines = block.splitlines()
        if not lines:
            continue
        match = EVIDENCE_MARKER_RE.match(lines[0])
        if match is None:
            continue
        number = int(match.group("number"))
        text = "\n".join(
            [EVIDENCE_MARKER_RE.sub("", lines[0], count=1), *lines[1:]]
        ).strip()
        if not text:
            raise ValueError(f"evidence unit {number} is empty")
        if number in units:
            raise ValueError(f"duplicate evidence unit {number}")
        units[number] = text

    expected = list(range(1, len(units) + 1))
    if list(units) != expected:
        raise ValueError(
            f"evidence units must be ordered and contiguous from 1; got {list(units)}"
        )
    if not units:
        raise ValueError("article has no evidence units")
    return units


def load_frozen_news_articles(data_dir: Path = DATA_DIR) -> list[dict[str, Any]]:
    """Load and validate all fixtures without importing or contacting DefeatBeta."""
    manifest_path = data_dir / MANIFEST_FILENAME
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    articles = manifest.get("articles")
    if not isinstance(articles, list):
        raise ValueError("manifest articles must be an array")

    tickers = tuple(article.get("ticker") for article in articles)
    if tickers != EXPECTED_TICKERS:
        raise ValueError(
            f"manifest must contain {EXPECTED_TICKERS} in order; got {tickers}"
        )

    loaded: list[dict[str, Any]] = []
    for article in articles:
        filename = article.get("filename")
        if not isinstance(filename, str) or Path(filename).name != filename:
            raise ValueError("manifest article filename must be a local basename")
        fixture_path = data_dir / filename
        content = fixture_path.read_bytes()
        actual_digest = content_digest(content)
        if actual_digest != article.get("sha256"):
            raise ValueError(f"{article['ticker']}: fixture digest changed")
        source = content.decode("utf-8")
        evidence = parse_evidence_units(source)
        if len(evidence) != article.get("evidence_unit_count"):
            raise ValueError(f"{article['ticker']}: evidence unit count changed")
        loaded.append(
            {
                "ticker": article["ticker"],
                "metadata": dict(article),
                "source": source,
                "evidence_units": evidence,
            }
        )
    return loaded
