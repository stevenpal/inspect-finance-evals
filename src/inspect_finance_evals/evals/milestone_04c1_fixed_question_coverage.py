"""Frozen question-bank contracts and validators for milestone 4C.1."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from inspect_finance_evals.evals.milestone_04a1_structured_transcript_summaries import (
    CATEGORY_KEYS,
    DATA_DIR,
    parse_transcript_paragraphs,
)

QAG_DIR = Path(__file__).resolve().parents[3] / "data" / "qag_coverage_benchmark" / "v1"
MANIFEST_PATH = QAG_DIR / "manifest.json"
BANK_VERSION = "1.0.0"
MATERIALITY_STRATA = {"critical", "important", "optional"}
EXPECTED_STATUSES = {"supported", "contradicted", "not_present"}
CASE_KINDS = {"source_supported", "single_mutation", "multi_mutation"}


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
    """Validate one versioned, evidence-linked fixed question bank."""
    _require_keys(bank, {"bank_id", "version", "ticker", "source_file", "questions"}, "bank")
    if bank["version"] != BANK_VERSION:
        raise ValueError("bank: unsupported version")
    questions = bank["questions"]
    if not isinstance(questions, list) or not 24 <= len(questions) <= 36:
        raise ValueError("bank: question count must be between 24 and 36")
    paragraphs = parse_transcript_paragraphs(transcript_text)
    ids: set[str] = set()
    categories = {key: 0 for key in CATEGORY_KEYS}
    strata = {key: 0 for key in sorted(MATERIALITY_STRATA)}
    for index, item in enumerate(questions):
        label = f"question {index}"
        _require_keys(item, {"id", "question", "reference_answer", "category", "materiality", "transcript_evidence"}, label)
        expected_id = f"{bank['ticker'].lower()}-q{index + 1:02d}"
        if item["id"] != expected_id or item["id"] in ids:
            raise ValueError(f"{label}: unstable or duplicate id")
        ids.add(item["id"])
        if not all(isinstance(item[key], str) and item[key].strip() for key in ("question", "reference_answer")):
            raise ValueError(f"{label}: question and answer must be non-empty strings")
        if item["category"] not in categories:
            raise ValueError(f"{label}: invalid category")
        if item["materiality"] not in MATERIALITY_STRATA:
            raise ValueError(f"{label}: invalid materiality")
        evidence = item["transcript_evidence"]
        if not isinstance(evidence, list) or not evidence or any(number not in paragraphs for number in evidence):
            raise ValueError(f"{label}: evidence reference is unavailable")
        categories[item["category"]] += 1
        strata[item["materiality"]] += 1
    if any(count == 0 for count in categories.values()) or any(count == 0 for count in strata.values()):
        raise ValueError("bank: every category and materiality stratum must be represented")
    return {"question_count": len(questions), "category_counts": categories, "materiality_counts": strata}


def validate_baseline(expectations: dict[str, Any], question_ids: set[str], partner_id: str) -> None:
    _require_keys(expectations, {"version", "source_supported_case_id", "statuses"}, "baseline")
    if expectations["version"] != BANK_VERSION or expectations["source_supported_case_id"] != partner_id:
        raise ValueError("baseline: version or source-supported reference mismatch")
    statuses = expectations["statuses"]
    if set(statuses) != question_ids:
        raise ValueError("baseline: question references do not exactly match bank")
    if any(status not in EXPECTED_STATUSES for status in statuses.values()):
        raise ValueError("baseline: invalid expected status")


def validate_overrides(overrides: dict[str, Any], question_ids: set[str], cases: dict[str, dict[str, Any]]) -> None:
    _require_keys(overrides, {"version", "cases"}, "overrides")
    if overrides["version"] != BANK_VERSION:
        raise ValueError("overrides: unsupported version")
    seen: set[str] = set()
    for entry in overrides["cases"]:
        _require_keys(entry, {"case_id", "source_supported_partner", "overrides"}, "override case")
        case = cases.get(entry["case_id"])
        if case is None or case["kind"] == "source_supported":
            raise ValueError(f"{entry['case_id']}: invalid candidate link")
        if case["source_supported_partner"] != entry["source_supported_partner"]:
            raise ValueError(f"{entry['case_id']}: invalid source-supported link")
        mutation_ids = {label["mutation_id"] for label in case["hidden_labels"]}
        for override in entry["overrides"]:
            _require_keys(override, {"question_id", "status", "mutation_ids", "note"}, "override")
            if override["question_id"] not in question_ids or override["status"] not in EXPECTED_STATUSES:
                raise ValueError(f"{entry['case_id']}: invalid question or status")
            if not override["mutation_ids"] or not set(override["mutation_ids"]) <= mutation_ids:
                raise ValueError(f"{entry['case_id']}: invalid or missing mutation link")
        seen.add(entry["case_id"])
    expected = {case_id for case_id, case in cases.items() if case["kind"] != "source_supported"}
    if seen != expected:
        raise ValueError("overrides: every mutation case must be represented")


def load_and_validate_benchmark() -> dict[str, Any]:
    """Load all local artifacts, validating digests and cross-file references."""
    manifest = _read_json(MANIFEST_PATH)
    _require_keys(manifest, {"benchmark_id", "version", "four_b", "transcripts"}, "manifest")
    if manifest["version"] != BANK_VERSION:
        raise ValueError("manifest: unsupported version")
    four_b_path = QAG_DIR.parents[1] / manifest["four_b"]["manifest_file"]
    if sha256_file(four_b_path) != manifest["four_b"]["sha256"]:
        raise ValueError("4B manifest digest mismatch")
    four_b = _read_json(four_b_path)
    cases = {case["id"]: case for case in four_b["cases"]}
    result = {"manifest": manifest, "transcripts": {}}
    for ticker, entry in manifest["transcripts"].items():
        artifacts = {}
        for kind in ("bank", "baseline", "overrides"):
            path = QAG_DIR / entry[kind]["file"]
            if sha256_file(path) != entry[kind]["sha256"]:
                raise ValueError(f"{ticker} {kind} digest mismatch")
            artifacts[kind] = _read_json(path)
        transcript = (DATA_DIR / entry["source_file"]).read_text(encoding="utf-8")
        distribution = validate_bank(artifacts["bank"], transcript)
        ids = {question["id"] for question in artifacts["bank"]["questions"]}
        validate_baseline(artifacts["baseline"], ids, entry["source_supported_case_id"])
        ticker_cases = {case_id: case for case_id, case in cases.items() if case["ticker"] == ticker}
        validate_overrides(artifacts["overrides"], ids, ticker_cases)
        result["transcripts"][ticker] = artifacts | {"distribution": distribution}
    return result
