from __future__ import annotations

import ast
from copy import deepcopy
import importlib.util
import inspect
import json
from pathlib import Path

import pandas as pd
import pytest

from inspect_finance_evals import news_fixtures
from inspect_finance_evals.news_fixtures import load_frozen_news_articles


SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "acquire_news_articles.py"
SCRIPT_SPEC = importlib.util.spec_from_file_location("acquire_news_articles", SCRIPT_PATH)
assert SCRIPT_SPEC is not None and SCRIPT_SPEC.loader is not None
acquisition = importlib.util.module_from_spec(SCRIPT_SPEC)
SCRIPT_SPEC.loader.exec_module(acquisition)


def _row(selection: acquisition.ArticleSelection) -> dict[str, object]:
    return {
        "uuid": selection.uuid,
        "symbol": selection.ticker,
        "title": selection.title,
        "publisher": selection.publisher,
        "report_date": selection.report_date,
        "type": selection.news_type,
        "link": selection.link,
        "news": [
            {
                "paragraph_number": 1,
                "highlight": "",
                "paragraph": "First complete paragraph.\n\nSecond complete paragraph.",
            }
        ],
    }


class _FakeNews:
    def __init__(self, selection: acquisition.ArticleSelection, mutate=None):
        self.selection = selection
        self.mutate = mutate

    def get_news(self, uuid: str) -> pd.DataFrame:
        assert uuid == self.selection.uuid
        row = _row(self.selection)
        if self.mutate is not None:
            self.mutate(row)
        return pd.DataFrame([row])


class _FakeTicker:
    mutations: dict[str, object] = {}

    def __init__(self, ticker: str):
        self.selection = next(
            item for item in acquisition.SELECTIONS if item.ticker == ticker
        )

    def news(self) -> _FakeNews:
        return _FakeNews(self.selection, self.mutations.get(self.selection.ticker))


def test_selections_lock_exactly_one_article_per_required_ticker() -> None:
    assert tuple(selection.ticker for selection in acquisition.SELECTIONS) == (
        "AAPL",
        "GOOGL",
        "MSFT",
    )
    assert len({selection.uuid for selection in acquisition.SELECTIONS}) == 3
    assert all(selection.publisher == "Yahoo Finance" for selection in acquisition.SELECTIONS)
    assert all(selection.news_type == "STORY" for selection in acquisition.SELECTIONS)


def test_acquisition_renders_ordered_logical_paragraphs() -> None:
    acquired = acquisition.acquire_articles(_FakeTicker)
    assert len(acquired) == 3
    for item in acquired:
        assert item["evidence_unit_count"] == 2
        assert "[1] First complete paragraph." in item["rendered"]
        assert "[2] Second complete paragraph." in item["rendered"]
        assert item["selection"].uuid in item["rendered"]


@pytest.mark.parametrize(
    "mutate, expected",
    [
        (lambda row: row.pop("news"), "missing columns"),
        (lambda row: row.__setitem__("title", "Changed"), "metadata changed"),
        (lambda row: row.__setitem__("news", []), "no non-empty"),
        (
            lambda row: row.__setitem__(
                "news", [{"paragraph_number": 1, "highlight": ""}]
            ),
            "missing paragraph",
        ),
    ],
)
def test_acquisition_rejects_incomplete_or_changed_records(mutate, expected) -> None:
    selection = acquisition.SELECTIONS[0]
    row = _row(selection)
    mutate(row)
    with pytest.raises(ValueError, match=expected):
        acquisition.render_article(selection, pd.DataFrame([row]))


def test_failed_acquisition_writes_no_placeholder_directory(tmp_path: Path) -> None:
    _FakeTicker.mutations = {
        "GOOGL": lambda row: row.__setitem__("news", []),
    }
    output = tmp_path / "news"
    try:
        with pytest.raises(ValueError, match="no non-empty"):
            acquired = acquisition.acquire_articles(_FakeTicker)
            acquisition.write_articles(acquired, output)
    finally:
        _FakeTicker.mutations = {}
    assert not output.exists()


def test_written_fixture_set_loads_and_validates_fully_offline(tmp_path: Path) -> None:
    output = tmp_path / "news"
    acquisition.write_articles(acquisition.acquire_articles(_FakeTicker), output)
    loaded = load_frozen_news_articles(output)
    assert [item["ticker"] for item in loaded] == ["AAPL", "GOOGL", "MSFT"]
    assert all(len(item["evidence_units"]) == 2 for item in loaded)

    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["dataset_version"] == acquisition.DATASET_VERSION
    assert all(article["sha256"] for article in manifest["articles"])
    assert all(article["content_word_count"] == 6 for article in manifest["articles"])


def test_offline_loader_has_no_defeatbeta_dependency() -> None:
    tree = ast.parse(inspect.getsource(news_fixtures))
    imported = {
        node.module or ""
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom)
    }
    imported.update(
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.Import)
        for alias in node.names
    )
    assert not any(name.startswith("defeatbeta") for name in imported)


def test_offline_loader_detects_fixture_drift(tmp_path: Path) -> None:
    output = tmp_path / "news"
    acquisition.write_articles(acquisition.acquire_articles(_FakeTicker), output)
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    fixture = output / manifest["articles"][0]["filename"]
    fixture.write_text(fixture.read_text(encoding="utf-8") + "drift", encoding="utf-8")
    with pytest.raises(ValueError, match="digest changed"):
        load_frozen_news_articles(output)


def test_manifest_ticker_set_is_exact(tmp_path: Path) -> None:
    output = tmp_path / "news"
    acquisition.write_articles(acquisition.acquire_articles(_FakeTicker), output)
    manifest_path = output / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    changed = deepcopy(manifest)
    changed["articles"].pop()
    manifest_path.write_text(json.dumps(changed), encoding="utf-8")
    with pytest.raises(ValueError, match="must contain"):
        load_frozen_news_articles(output)
