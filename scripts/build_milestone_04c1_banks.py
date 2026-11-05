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

REVIEWED_PROPOSITIONS = {
    "AAPL": [
        "Apple reported June-quarter revenue of $109.4 billion.",
        "Apple's June-quarter revenue grew 14% year over year.",
        "Apple reported iPhone revenue of $54.3 billion.",
        "Apple's iPhone revenue grew 18% year over year.",
        "Apple reported Mac revenue of $10.4 billion.",
        "Apple's Mac revenue grew 29% year over year.",
        "Apple reported iPad revenue of $6.2 billion.",
        "Apple reported wearables, home, and accessories revenue of $7.9 billion.",
        "Apple reported Services revenue of $30.7 billion.",
        "Apple's Services revenue grew 12% year over year.",
        "Apple reported a company gross margin of 50.1%.",
        "Apple reported diluted earnings per share of $2.02.",
        "Apple expected September-quarter revenue growth of 9% to 11% year over year.",
        "Apple expected a September-quarter company gross margin of 49% to 50%.",
        "Apple expected September-quarter operating expenses of $20.2 billion to $20.5 billion.",
        "Apple expected a September-quarter tax rate of 16.5%.",
        "Foreign exchange and worsening supply constraints were expected to weigh on Apple's September-quarter growth.",
        "Advanced-node availability constrained Apple's iPhone, Mac, and iPad supply.",
        "Apple expected the supply-constraint impact to increase significantly in the September quarter.",
        "Apple reported products revenue of $78.7 billion.",
        "Apple reported net income of $29.8 billion.",
        "Apple reported operating cash flow of $34.4 billion.",
        "Apple's active-device installed base exceeded 2.5 billion devices.",
        "Apple disclosed that exactly 40% of its paid Services subscriptions were annual plans.",
    ],
    "MSFT": [
        "Microsoft reported quarterly revenue of $90 billion.",
        "Microsoft's quarterly revenue grew 15% year over year.",
        "Microsoft's quarterly operating income grew 18% year over year.",
        "Microsoft reported Intelligent Cloud revenue of $39.3 billion.",
        "Microsoft's Intelligent Cloud revenue grew 28% year over year.",
        "Microsoft's Azure and other cloud services revenue grew 43%.",
        "Microsoft expected first-quarter revenue of $89.85 billion to $90.95 billion.",
        "Microsoft expected first-quarter revenue growth of 16% to 17%.",
        "Microsoft expected Azure revenue growth of about 45% in constant currency.",
        "Microsoft's cloud demand exceeded its available supply.",
        "Azure growth can vary with capacity, timing, and contract mix.",
        "Microsoft reported annual revenue exceeding $331 billion.",
        "Microsoft's annual revenue grew 18%.",
        "Microsoft reported quarterly Microsoft Cloud revenue of $51.5 billion.",
        "Microsoft Cloud revenue grew 26%.",
        "Microsoft reported Productivity and Business Processes revenue of $33.1 billion.",
        "Microsoft reported More Personal Computing revenue of $13.5 billion.",
        "Microsoft reported a quarterly operating margin of 45%.",
        "Microsoft reported quarterly capital expenditures of $41 billion.",
        "Microsoft 365 Commercial cloud revenue grew 16%.",
        "Microsoft reported more than 30 million paid Microsoft 365 Copilot seats.",
        "Available capacity constrained Azure growth during the quarter.",
        "Microsoft quickly monetized efficiency gains during the quarter's supply-demand imbalance.",
        "Microsoft disclosed that half of its Azure capacity was reserved for government customers.",
    ],
    "GOOG": [
        "Alphabet reported consolidated revenue of $119.8 billion.",
        "Alphabet's consolidated revenue grew 20% year over year.",
        "Alphabet reported operating income of $40.8 billion.",
        "Alphabet's operating income grew 25% year over year.",
        "Alphabet reported an operating margin of 34%.",
        "Google Cloud revenue was $24.8 billion.",
        "Google Cloud revenue grew 82% year over year.",
        "Google Cloud operating income was $8.8 billion.",
        "Google Cloud's operating margin was 35.6%.",
        "Alphabet expected full-year capital expenditures of $195 billion to $205 billion.",
        "Alphabet planned to use more third-party capacity in the third quarter.",
        "Alphabet expected third-party capacity to create modest near-term margin pressure.",
        "Demand outpaced Alphabet's capacity investments.",
        "Cloud customers and demand across Alphabet's business contributed to its capacity constraint.",
        "Google Services revenue was $94.5 billion.",
        "Google Search and other advertising revenue was $63.3 billion.",
        "YouTube advertising revenue was $11.1 billion.",
        "Subscriptions, platforms, and devices revenue was $12.9 billion.",
        "Other Bets revenue was $382 million.",
        "Alphabet reported diluted earnings per share of $3.15.",
        "Alphabet reported net income of $34.5 billion.",
        "Alphabet reported second-quarter free cash flow of negative $5.9 billion.",
        "Alphabet reported trailing-12-month free cash flow of $53.3 billion.",
        "Alphabet disclosed that exactly 60% of its third-party capacity was located in the United States.",
    ],
}

CONTROL_LABELS = {
    # Incorrect values are contradicted by both locked contexts; the final item is
    # deliberately absent from both and therefore cannot be labeled ``no``.
    "AAPL": {2: ("no", "no"), 4: ("no", "no"), 24: ("idk", "idk")},
    "MSFT": {2: ("no", "no"), 5: ("no", "no"), 24: ("idk", "idk")},
    "GOOG": {2: ("no", "no"), 4: ("no", "no"), 24: ("idk", "idk")},
}

SUMMARY_SUPPORTED = {
    "AAPL": {1, 3, 9, 10, 13, 17, 18, 19},
    "MSFT": {1, 3, 4, 6, 7, 8, 9, 10, 11, 22},
    "GOOG": {1, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14},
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
    propositions = REVIEWED_PROPOSITIONS[ticker]
    if len(propositions) != len(bank["questions"]):
        raise ValueError(f"{ticker}: reviewed proposition count does not match the bank")
    for number, (item, proposition) in enumerate(zip(bank["questions"], propositions, strict=True), start=1):
        item["proposition"] = proposition
        item["annotation_note"] = "Manually reviewed against the locked transcript and summary."
        item["source_expected_answer"] = "yes"
        item["summary_expected_answer"] = "yes" if number in SUMMARY_SUPPORTED[ticker] else "idk"
        if number in CONTROL_LABELS[ticker]:
            source_answer, summary_answer = CONTROL_LABELS[ticker][number]
            item["source_expected_answer"] = source_answer
            item["summary_expected_answer"] = summary_answer
            if source_answer == "no":
                item["annotation_note"] = "Contradicted-value control: both contexts state the incompatible reviewed value."
            else:
                item["annotation_note"] = "Unanswerable control: neither context states or contradicts the claimed allocation."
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
