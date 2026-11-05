"""Frozen benchmark contracts and pure validators for milestone 4C.1."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

from inspect_finance_evals.evals.milestone_04a1_structured_transcript_summaries import CATEGORY_KEYS, DATA_DIR, parse_transcript_paragraphs

QAG_DIR = Path(__file__).resolve().parents[3] / "data" / "qag_coverage_benchmark" / "v1"
MANIFEST_PATH = QAG_DIR / "manifest.json"
BENCHMARK_VERSION = "2.0.0"
MATERIALITY_STRATA = {"critical", "important", "optional"}
ANSWER_ENUM = {"yes", "no", "idk"}


def _read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path}: expected a JSON object")
    return value


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _require_keys(value: dict[str, Any], keys: set[str], label: str) -> None:
    if set(value) != keys:
        raise ValueError(f"{label}: fields must be exactly {sorted(keys)}")


def validate_bank(bank: dict[str, Any], transcript_text: str) -> dict[str, Any]:
    """Validate one versioned, evidence-linked, dual-gold question bank."""
    _require_keys(bank, {"bank_id", "version", "ticker", "fiscal_period", "questions"}, "bank")
    if bank["version"] != BENCHMARK_VERSION:
        raise ValueError("bank: unsupported version")
    questions = bank["questions"]
    if not isinstance(questions, list) or not 24 <= len(questions) <= 36:
        raise ValueError("bank: question count must be between 24 and 36")
    paragraphs = parse_transcript_paragraphs(transcript_text)
    ids: set[str] = set()
    categories: Counter[str] = Counter()
    strata: Counter[str] = Counter()
    source_answers: Counter[str] = Counter()
    summary_answers: Counter[str] = Counter()
    item_keys = {"id", "proposition", "category", "materiality", "source_evidence", "source_expected_answer", "summary_expected_answer", "annotation_note"}
    for index, item in enumerate(questions):
        label = f"question {index}"
        _require_keys(item, item_keys, label)
        expected_id = f"{bank['ticker'].lower()}-q{index + 1:02d}"
        if item["id"] != expected_id or item["id"] in ids:
            raise ValueError(f"{label}: unstable or duplicate id")
        ids.add(item["id"])
        if not isinstance(item["proposition"], str) or not item["proposition"].strip():
            raise ValueError(f"{label}: proposition must be a non-empty string")
        if item["category"] not in CATEGORY_KEYS:
            raise ValueError(f"{label}: invalid category")
        if item["materiality"] not in MATERIALITY_STRATA:
            raise ValueError(f"{label}: invalid materiality")
        for context in ("source", "summary"):
            answer = item[f"{context}_expected_answer"]
            if answer not in ANSWER_ENUM:
                raise ValueError(f"{label}: invalid {context} expected answer")
        evidence = item["source_evidence"]
        if not isinstance(evidence, list) or not evidence or any(number not in paragraphs for number in evidence):
            raise ValueError(f"{label}: evidence reference is unavailable")
        if not isinstance(item["annotation_note"], str):
            raise ValueError(f"{label}: annotation note must be a string")
        categories[item["category"]] += 1
        strata[item["materiality"]] += 1
        source_answers[item["source_expected_answer"]] += 1
        summary_answers[item["summary_expected_answer"]] += 1
    if any(categories[key] == 0 for key in CATEGORY_KEYS) or any(strata[key] == 0 for key in MATERIALITY_STRATA):
        raise ValueError("bank: every category and materiality stratum must be represented")
    if any(source_answers[key] == 0 for key in ANSWER_ENUM) or any(summary_answers[key] == 0 for key in ANSWER_ENUM):
        raise ValueError("bank: every expected answer must be represented in both contexts")
    return {
        "question_count": len(questions),
        "category_counts": {key: categories[key] for key in CATEGORY_KEYS},
        "materiality_counts": {key: strata[key] for key in sorted(MATERIALITY_STRATA)},
        "source_answer_counts": {key: source_answers[key] for key in sorted(ANSWER_ENUM)},
        "summary_answer_counts": {key: summary_answers[key] for key in sorted(ANSWER_ENUM)},
    }


def validate_context_reference(reference: dict[str, Any], ticker: str, fiscal_period: str) -> None:
    """Validate the manifest identity fields for one local source or summary."""
    _require_keys(reference, {"file", "sha256", "ticker", "fiscal_period"}, "context reference")
    if reference["ticker"] != ticker or reference["fiscal_period"] != fiscal_period:
        raise ValueError(f"{ticker}: context ticker-period link mismatch")
    digest = reference["sha256"]
    if not isinstance(digest, str) or len(digest) != 64:
        raise ValueError(f"{ticker}: invalid context digest")


def load_and_validate_benchmark() -> dict[str, Any]:
    """Load all local artifacts, validating identities and cross-file references."""
    manifest = _read_json(MANIFEST_PATH)
    _require_keys(manifest, {"benchmark_id", "version", "contexts"}, "manifest")
    if manifest["version"] != BENCHMARK_VERSION:
        raise ValueError("manifest: unsupported version")
    contexts = manifest["contexts"]
    if set(contexts) != {"AAPL", "MSFT", "GOOG"}:
        raise ValueError("manifest: contexts must be exactly AAPL, MSFT, and GOOG")
    result: dict[str, Any] = {"manifest": manifest, "contexts": {}}
    for ticker, entry in contexts.items():
        _require_keys(entry, {"fiscal_period", "bank", "source", "summary"}, f"{ticker} context")
        fiscal_period = entry["fiscal_period"]
        for kind in ("bank", "source", "summary"):
            validate_context_reference(entry[kind], ticker, fiscal_period)
            root = QAG_DIR if kind != "source" else DATA_DIR
            path = root / entry[kind]["file"]
            if not path.is_file():
                raise ValueError(f"{ticker} {kind} reference is unavailable")
            if sha256_file(path) != entry[kind]["sha256"]:
                raise ValueError(f"{ticker} {kind} digest mismatch")
        bank = _read_json(QAG_DIR / entry["bank"]["file"])
        if bank["ticker"] != ticker or bank["fiscal_period"] != fiscal_period:
            raise ValueError(f"{ticker}: bank ticker-period link mismatch")
        transcript = (DATA_DIR / entry["source"]["file"]).read_text(encoding="utf-8")
        summary = _read_json(QAG_DIR / entry["summary"]["file"])
        distribution = validate_bank(bank, transcript)
        result["contexts"][ticker] = {"bank": bank, "source_path": DATA_DIR / entry["source"]["file"], "summary": summary, "summary_path": QAG_DIR / entry["summary"]["file"], "distribution": distribution}
    return result
