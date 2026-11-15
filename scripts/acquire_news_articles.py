"""Acquire the three explicitly selected Milestone 4E DefeatBeta articles once."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any

from defeatbeta_api.data.ticker import Ticker

from inspect_finance_evals.news_fixtures import (
    DATA_DIR,
    MANIFEST_FILENAME,
    content_digest,
    load_frozen_news_articles,
    parse_evidence_units,
)


DATASET_VERSION = "2026-11-15T05:23:56Z"
ARTICLE_TYPE = "original_yahoo_finance_technology_story"
NORMALIZATION = "source_news_items_split_on_nonempty_newline_paragraphs_v1"
REQUIRED_COLUMNS = {
    "uuid",
    "symbol",
    "title",
    "publisher",
    "report_date",
    "type",
    "link",
    "news",
}


@dataclass(frozen=True)
class ArticleSelection:
    ticker: str
    uuid: str
    title: str
    publisher: str
    report_date: str
    news_type: str
    link: str

    @property
    def filename(self) -> str:
        return f"{self.ticker.lower()}_{self.report_date}_{self.uuid[:8]}.txt"


SELECTIONS = (
    ArticleSelection(
        ticker="AAPL",
        uuid="ac422392-8849-4c56-9987-715f0a4314a2",
        title="SpaceX's Starlink could pose 3 big risks to Apple, BofA warns",
        publisher="Yahoo Finance",
        report_date="2026-10-12",
        news_type="STORY",
        link=(
            "https://finance.yahoo.com/technology/article/"
            "spacexs-starlink-could-pose-3-big-risks-to-apple-bofa-warns-"
            "175500290.html"
        ),
    ),
    ArticleSelection(
        ticker="GOOGL",
        uuid="b44c2a47-c166-44db-8132-b2a855fc7211",
        title="YouTube isn't just dominating TV — it's dominating Google",
        publisher="Yahoo Finance",
        report_date="2026-10-30",
        news_type="STORY",
        link=(
            "https://finance.yahoo.com/technology/article/"
            "youtube-isnt-just-dominating-tv--its-dominating-google-"
            "100000529.html"
        ),
    ),
    ArticleSelection(
        ticker="MSFT",
        uuid="7174b314-05be-4d15-9169-cc44b8bf61ac",
        title=(
            "Microsoft reveals Maia 300 AI chip as it works to reduce dependence "
            "on Nvidia, AMD"
        ),
        publisher="Yahoo Finance",
        report_date="2026-10-12",
        news_type="STORY",
        link=(
            "https://finance.yahoo.com/technology/article/"
            "microsoft-reveals-maia-300-ai-chip-as-it-works-to-reduce-"
            "dependence-on-nvidia-amd-130000212.html"
        ),
    ),
)


def _logical_paragraphs(news_items: Any) -> list[str]:
    if isinstance(news_items, (str, bytes, Mapping)) or not isinstance(
        news_items, Iterable
    ):
        raise ValueError("DefeatBeta news body must be an array of paragraph objects")

    paragraphs: list[str] = []
    for item in news_items:
        if not isinstance(item, Mapping):
            raise ValueError("DefeatBeta news item must be an object")
        paragraph = item.get("paragraph")
        if paragraph is None:
            raise ValueError("DefeatBeta news item is missing paragraph text")
        paragraphs.extend(line.strip() for line in str(paragraph).splitlines() if line.strip())
    if not paragraphs:
        raise ValueError("DefeatBeta returned no non-empty article paragraphs")
    return paragraphs


def _validate_metadata(selection: ArticleSelection, row: Mapping[str, Any]) -> None:
    expected = {
        "uuid": selection.uuid,
        "symbol": selection.ticker,
        "title": selection.title,
        "publisher": selection.publisher,
        "report_date": selection.report_date,
        "type": selection.news_type,
        "link": selection.link,
    }
    mismatches = {
        key: {"expected": value, "actual": str(row.get(key))}
        for key, value in expected.items()
        if str(row.get(key)) != value
    }
    if mismatches:
        raise ValueError(
            f"{selection.ticker}: selected article metadata changed: {mismatches}"
        )


def render_article(selection: ArticleSelection, record: Any) -> tuple[str, int]:
    """Validate one selected row and render stable local evidence units."""
    if record.empty:
        raise ValueError(f"{selection.ticker}: DefeatBeta returned an empty article")
    missing = REQUIRED_COLUMNS.difference(record.columns)
    if missing:
        raise ValueError(
            f"{selection.ticker}: DefeatBeta response is missing columns: "
            f"{', '.join(sorted(missing))}"
        )
    if len(record.index) != 1:
        raise ValueError(f"{selection.ticker}: expected exactly one selected article row")

    row = record.iloc[0].to_dict()
    _validate_metadata(selection, row)
    paragraphs = _logical_paragraphs(row["news"])
    header = (
        f"Target ticker: {selection.ticker}\n"
        f"Article UUID: {selection.uuid}\n"
        f"Title: {selection.title}\n"
        f"Publisher: {selection.publisher}\n"
        f"Publication date: {selection.report_date}\n"
        f"Type: {selection.news_type}\n"
        f"Link: {selection.link}\n"
        "Source: DefeatBeta stock_news dataset\n"
        f"Dataset version: {DATASET_VERSION}\n"
        f"Evidence normalization: {NORMALIZATION}\n"
    )
    evidence = "\n\n".join(
        f"[{number}] {paragraph}"
        for number, paragraph in enumerate(paragraphs, start=1)
    )
    return f"{header}\n{evidence}\n", len(paragraphs)


def acquire_articles(
    ticker_factory: Callable[[str], Any] = Ticker,
) -> list[dict[str, Any]]:
    """Fetch and validate all selections in memory before any file is written."""
    acquired: list[dict[str, Any]] = []
    for selection in SELECTIONS:
        record = ticker_factory(selection.ticker).news().get_news(selection.uuid)
        rendered, evidence_count = render_article(selection, record)
        acquired.append(
            {
                "selection": selection,
                "rendered": rendered,
                "evidence_unit_count": evidence_count,
            }
        )
    return acquired


def write_articles(
    acquired: list[dict[str, Any]], data_dir: Path = DATA_DIR
) -> None:
    """Write a complete validated acquisition and its digest manifest."""
    if tuple(item["selection"] for item in acquired) != SELECTIONS:
        raise ValueError("acquired articles do not exactly match explicit selections")

    data_dir.mkdir(parents=True, exist_ok=True)
    manifest_articles: list[dict[str, Any]] = []
    for item in acquired:
        selection: ArticleSelection = item["selection"]
        rendered = item["rendered"]
        encoded = rendered.encode("utf-8")
        (data_dir / selection.filename).write_bytes(encoded)
        manifest_articles.append(
            {
                **asdict(selection),
                "type": selection.news_type,
                "filename": selection.filename,
                "article_type": ARTICLE_TYPE,
                "acquisition_provenance": "defeatbeta_api.Ticker.news().get_news",
                "dataset_version": DATASET_VERSION,
                "normalization": NORMALIZATION,
                "evidence_unit_count": item["evidence_unit_count"],
                "content_word_count": sum(
                    len(text.split()) for text in parse_evidence_units(rendered).values()
                ),
                "sha256": content_digest(encoded),
            }
        )

    manifest = {
        "benchmark_id": "milestone-04e-frozen-news-articles",
        "benchmark_version": "1.0.0",
        "source_dataset": "defeatbeta/yahoo-finance-data stock_news",
        "dataset_version": DATASET_VERSION,
        "article_type": ARTICLE_TYPE,
        "normalization": NORMALIZATION,
        "articles": manifest_articles,
    }
    (data_dir / MANIFEST_FILENAME).write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    load_frozen_news_articles(data_dir)


def main() -> None:
    acquired = acquire_articles()
    write_articles(acquired)
    for fixture in load_frozen_news_articles():
        metadata = fixture["metadata"]
        print(
            f"Wrote {metadata['filename']} "
            f"({metadata['evidence_unit_count']} evidence units, "
            f"sha256={metadata['sha256']})"
        )


if __name__ == "__main__":
    main()
