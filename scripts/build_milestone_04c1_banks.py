"""Migrate milestone 4C.1 fixtures to the closed-proposition context contract."""

import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/qag_coverage_benchmark/v1"
TRANSCRIPTS = ROOT / "data/earnings_call_transcripts"
SUMMARIES = ROOT / "data/holistic_summary_benchmark/v2/source_supported"
VERSION = "2.0.0"
PERIODS = {"AAPL": "FY2026 Q3", "MSFT": "FY2026 Q4", "GOOG": "FY2026 Q2"}
SUMMARY_FILES = {
    "AAPL": "aapl_fy2026_q3.json",
    "MSFT": "msft_fy2026_q4.json",
    "GOOG": "goog_fy2026_q2.json",
}
SOURCE_FILES = {
    "AAPL": "aapl_fy2026_q3.txt",
    "MSFT": "msft_fy2026_q4.txt",
    "GOOG": "goog_fy2026_q2.txt",
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


contexts = {}
for ticker in ("AAPL", "MSFT", "GOOG"):
    bank_path = OUT / "banks" / f"{ticker.lower()}.json"
    bank = json.loads(bank_path.read_text(encoding="utf-8"))
    if bank["version"] != VERSION or bank["ticker"] != ticker or bank["fiscal_period"] != PERIODS[ticker]:
        raise ValueError(f"{ticker}: bank identity does not match the frozen benchmark")
    dump(bank_path, bank)

    summary_source = SUMMARIES / SUMMARY_FILES[ticker]
    summary_relative = Path("summaries") / SUMMARY_FILES[ticker]
    summary_path = OUT / summary_relative
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(summary_source, summary_path)
    source_file = SOURCE_FILES[ticker]
    source_path = TRANSCRIPTS / source_file
    common = {"ticker": ticker, "fiscal_period": PERIODS[ticker]}
    contexts[ticker] = {
        "fiscal_period": PERIODS[ticker],
        "bank": {"file": str(bank_path.relative_to(OUT)), "sha256": digest(bank_path), **common},
        "source": {"file": source_file, "sha256": digest(source_path), **common},
        "summary": {"file": str(summary_relative), "sha256": digest(summary_path), **common},
    }

dump(OUT / "manifest.json", {
    "benchmark_id": "milestone-04c1-fixed-question-answering",
    "version": VERSION,
    "contexts": contexts,
})
