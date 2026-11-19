from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_readme_documents_complete_4e_operation_and_metric_extraction() -> None:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    required = (
        "milestone_04e_multi_company_news_qag.py@multi_company_news_qag",
        "aapl-multi-company-news-qag", "googl-multi-company-news-qag",
        "msft-multi-company-news-qag", "ollama/gemma4:e2b",
        "summarizer_model", "generator_model", "answerer_model",
        "logs/milestone_04e", "data/news_articles/manifest.json",
        "160 content words", "six claims total", "no structural cardinality",
        "article-driven emphasis", "valid JSON",
        "metadata.aggregate.paths.coverage.coverage",
        "metadata.aggregate.paths.alignment.alignment",
        "generating_context_yes_rate", "numerator", "denominator",
        "coverage_contradiction", "alignment_unsupported",
        "inventory.exclusions", "value: null", "fixture-specific transfer",
        "not a\ncontrolled news benchmark",
    )
    assert all(item in text for item in required)


def test_review_checklist_is_complete_from_one_saved_record() -> None:
    text = (ROOT / "data/news_articles/4E_REVIEW.md").read_text(encoding="utf-8")
    required = (
        "Ticker", "Article UUID", "Inspect log", "Summarizer / generator / answerer",
        "raw response", "Eligibility", "deterministic", "claimant", "factual status",
        "citation", "Source-derived coverage", "Summary-derived alignment",
        "Generated / usable / excluded", "Generating-context control yes",
        "Coverage numerator / denominator", "Alignment numerator / denominator",
        "Attempted / completed", "elapsed times", "no combined quality score",
    )
    assert all(item in text for item in required)


def test_results_keep_transfer_findings_and_metric_families_separate() -> None:
    text = (ROOT / "data/news_articles/4E_RESULTS.md").read_text(encoding="utf-8")
    required = (
        "ollama/gemma4:e2b", "e2b-smoke-final", "e2b-epoch-final",
        "AAPL", "GOOGL", "MSFT", "6/8", "6/6", "value: null",
        "not coverage\nor alignment zeros", "Coverage", "Alignment",
        "Contamination", "Operations", "no combined quality score",
        "do not establish\ngeneral financial-news validity",
        "predate the later contract revision", "no longer make the summaries ineligible",
    )
    assert all(item in text for item in required)
