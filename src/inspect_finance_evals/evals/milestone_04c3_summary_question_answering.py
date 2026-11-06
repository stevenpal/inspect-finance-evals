"""Frozen benchmark contracts and offline validators for milestone 4C.3."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

from inspect_finance_evals.evals.milestone_04a1_structured_transcript_summaries import (
    CATEGORY_KEYS,
    parse_transcript_paragraphs,
)
from inspect_finance_evals.evals.milestone_04c_qag_answering import ANSWER_ENUM

BENCHMARK_DIR = (
    Path(__file__).resolve().parents[3] / "data" / "qag_alignment_benchmark" / "v1"
)
MANIFEST_PATH = BENCHMARK_DIR / "manifest.json"
BENCHMARK_ID = "milestone-04c3-summary-question-answering"
BENCHMARK_VERSION = "1.0.0"
MATERIALITY_STRATA = {"critical", "important", "optional"}
PROPOSITION_KINDS = {
    "positive",
    "contradiction_control",
    "source_omission_control",
    "unanswerable_control",
}
EXPECTED_KIND_COUNTS = {
    "positive": 8,
    "contradiction_control": 2,
    "source_omission_control": 1,
    "unanswerable_control": 1,
}


def _read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"{path}: referenced file is unavailable") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{path}: expected a JSON object")
    return value


def sha256_file(path: Path) -> str:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except FileNotFoundError as exc:
        raise ValueError(f"{path}: referenced file is unavailable") from exc


def _require_keys(value: dict[str, Any], keys: set[str], label: str) -> None:
    if set(value) != keys:
        raise ValueError(f"{label}: fields must be exactly {sorted(keys)}")


def validate_context_reference(
    reference: dict[str, Any], ticker: str, fiscal_period: str, label: str
) -> Path:
    """Validate and resolve one digest-locked local artifact reference."""
    _require_keys(reference, {"file", "sha256", "ticker", "fiscal_period"}, label)
    if reference["ticker"] != ticker or reference["fiscal_period"] != fiscal_period:
        raise ValueError(f"{ticker}: {label} ticker-period identity mismatch")
    if not isinstance(reference["sha256"], str) or len(reference["sha256"]) != 64:
        raise ValueError(f"{ticker}: invalid {label} digest")
    path = (BENCHMARK_DIR / reference["file"]).resolve()
    if not path.is_file():
        raise ValueError(f"{ticker}: {label} referenced file is unavailable")
    if sha256_file(path) != reference["sha256"]:
        raise ValueError(f"{ticker}: {label} digest mismatch")
    return path


def validate_bank(bank: dict[str, Any], transcript_text: str) -> dict[str, Any]:
    """Validate a manually adjudicated 12-item alignment bank."""
    _require_keys(bank, {"bank_id", "version", "ticker", "fiscal_period", "items"}, "bank")
    if bank["version"] != BENCHMARK_VERSION:
        raise ValueError("bank: unsupported version")
    items = bank["items"]
    if not isinstance(items, list) or len(items) != 12:
        raise ValueError("bank: item count must be exactly 12")
    paragraphs = parse_transcript_paragraphs(transcript_text)
    item_keys = {
        "id", "proposition", "category", "materiality", "proposition_kind",
        "source_evidence", "source_expected_answer", "summary_expected_answer",
        "annotation_note",
    }
    categories: Counter[str] = Counter()
    kinds: Counter[str] = Counter()
    source_answers: Counter[str] = Counter()
    summary_answers: Counter[str] = Counter()
    for index, item in enumerate(items, start=1):
        label = f"item {index}"
        _require_keys(item, item_keys, label)
        expected_id = f"{bank['ticker'].lower()}-a{index:02d}"
        if item["id"] != expected_id:
            raise ValueError(f"{label}: unstable id")
        if not isinstance(item["proposition"], str) or not item["proposition"].strip():
            raise ValueError(f"{label}: proposition must be non-empty")
        if item["category"] not in CATEGORY_KEYS:
            raise ValueError(f"{label}: invalid category")
        if item["materiality"] not in MATERIALITY_STRATA:
            raise ValueError(f"{label}: invalid materiality")
        kind = item["proposition_kind"]
        if kind not in PROPOSITION_KINDS:
            raise ValueError(f"{label}: invalid proposition kind")
        evidence = item["source_evidence"]
        if not isinstance(evidence, list) or not evidence or any(p not in paragraphs for p in evidence):
            raise ValueError(f"{label}: source evidence reference is unavailable")
        if not isinstance(item["annotation_note"], str) or not item["annotation_note"].strip():
            raise ValueError(f"{label}: annotation note must be non-empty")
        source_answer = item["source_expected_answer"]
        summary_answer = item["summary_expected_answer"]
        if source_answer not in ANSWER_ENUM or summary_answer not in ANSWER_ENUM:
            raise ValueError(f"{label}: invalid expected answer")
        expected_answers = {
            "positive": ("yes", "yes"),
            "contradiction_control": ("no", "no"),
            "source_omission_control": ("yes", "idk"),
            "unanswerable_control": ("idk", "idk"),
        }[kind]
        if (source_answer, summary_answer) != expected_answers:
            raise ValueError(f"{label}: answers do not match proposition-kind semantics")
        categories[item["category"]] += 1
        kinds[kind] += 1
        source_answers[source_answer] += 1
        summary_answers[summary_answer] += 1
    if kinds != Counter(EXPECTED_KIND_COUNTS):
        raise ValueError("bank: proposition-kind counts must be 8/2/1/1")
    if any(categories[category] == 0 for category in CATEGORY_KEYS):
        raise ValueError("bank: positive inventory must cover every category")
    positive_categories = Counter(
        item["category"] for item in items if item["proposition_kind"] == "positive"
    )
    if any(positive_categories[category] == 0 for category in CATEGORY_KEYS):
        raise ValueError("bank: positive inventory must cover every category")
    if summary_answers != Counter({"yes": 8, "no": 2, "idk": 2}):
        raise ValueError("bank: summary answer counts must be 8 yes/2 no/2 idk")
    if set(source_answers) != ANSWER_ENUM:
        raise ValueError("bank: all source answers must be represented")
    return {
        "item_count": len(items),
        "proposition_kind_counts": dict(kinds),
        "positive_category_counts": {
            category: positive_categories[category] for category in CATEGORY_KEYS
        },
        "source_answer_counts": {answer: source_answers[answer] for answer in sorted(ANSWER_ENUM)},
        "summary_answer_counts": {answer: summary_answers[answer] for answer in sorted(ANSWER_ENUM)},
    }


def load_and_validate_benchmark() -> dict[str, Any]:
    """Load the complete benchmark locally and fail closed on identity drift."""
    manifest = _read_json(MANIFEST_PATH)
    _require_keys(manifest, {"benchmark_id", "version", "contexts"}, "manifest")
    if manifest["benchmark_id"] != BENCHMARK_ID or manifest["version"] != BENCHMARK_VERSION:
        raise ValueError("manifest: unsupported benchmark identity or version")
    if list(manifest["contexts"]) != ["AAPL", "MSFT", "GOOG"]:
        raise ValueError("manifest: contexts must be ordered AAPL, MSFT, GOOG")
    loaded: dict[str, Any] = {"manifest": manifest, "contexts": {}}
    for ticker, entry in manifest["contexts"].items():
        _require_keys(entry, {"fiscal_period", "bank", "source", "summary"}, f"{ticker} context")
        period = entry["fiscal_period"]
        paths = {
            kind: validate_context_reference(entry[kind], ticker, period, kind)
            for kind in ("bank", "source", "summary")
        }
        bank = _read_json(paths["bank"])
        if bank["ticker"] != ticker or bank["fiscal_period"] != period:
            raise ValueError(f"{ticker}: bank ticker-period identity mismatch")
        distribution = validate_bank(bank, paths["source"].read_text(encoding="utf-8"))
        loaded["contexts"][ticker] = {"bank": bank, "paths": paths, "distribution": distribution}
    return loaded
