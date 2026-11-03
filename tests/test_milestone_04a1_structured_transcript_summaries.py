import asyncio
from copy import deepcopy
import json
import socket
from types import SimpleNamespace

import pytest
from inspect_ai.scorer import Target

from inspect_finance_evals.evals.milestone_04a1_structured_transcript_summaries import (
    CATEGORY_INSTRUCTIONS,
    CATEGORY_KEYS,
    COMPANY_ALIASES,
    COMPONENT_NAMES,
    DATA_DIR,
    PROMPT,
    RESPONSE_SCHEMA,
    RESPONSE_TEMPLATE,
    STRUCTURED_SUMMARY_SCHEMA,
    SUMMARY_CONTRACT_METADATA,
    TRANSCRIPTS,
    count_content_words,
    evaluate_diagnostics,
    parse_response,
    structured_transcript_summaries,
    structured_transcript_summary_scorer,
    validate_response,
)


EVIDENCE = {
    1: "Apple reported $10.5 billion in revenue, up 12.5%, on July 30, 2026.",
    2: "Services generated $1,234 million on 2026-07-30.",
    3: "Management expects growth despite supply constraints.",
    4: "Foreign exchange remains a risk.",
}


def summary(
    quarterly: str = "Apple reported $10.5 billion in revenue, up 12.5%, on July 30, 2026.",
    product: str = "Services generated $1,234 million on 2026-07-30.",
    outlook: str = "Management expects growth.",
    risk: str = "Foreign exchange remains a risk.",
) -> dict[str, dict[str, object]]:
    return {
        "quarterly_performance": {"text": quarterly, "citations": [1]},
        "product_or_segment": {"text": product, "citations": [2]},
        "outlook": {"text": outlook, "citations": [3]},
        "risk_or_uncertainty": {"text": risk, "citations": [4]},
    }


def response(**kwargs: str) -> str:
    return json.dumps(summary(**kwargs))


def test_fixed_schema_and_category_instructions_are_in_task() -> None:
    assert tuple(STRUCTURED_SUMMARY_SCHEMA["required"]) == CATEGORY_KEYS
    assert STRUCTURED_SUMMARY_SCHEMA["additionalProperties"] is False
    for key in CATEGORY_KEYS:
        category = STRUCTURED_SUMMARY_SCHEMA["properties"][key]
        assert category["required"] == ["text", "citations"]
        assert category["additionalProperties"] is False
        assert CATEGORY_INSTRUCTIONS[key] in PROMPT
    assert "no more than 180 content words" in PROMPT


def test_prompt_teaches_complete_response_shape_and_citation_semantics() -> None:
    prompt_template = json.loads(RESPONSE_TEMPLATE)
    assert tuple(prompt_template) == CATEGORY_KEYS
    assert RESPONSE_TEMPLATE in PROMPT
    for key in CATEGORY_KEYS:
        assert set(prompt_template[key]) == {"text", "citations"}
        assert isinstance(prompt_template[key]["text"], str)
        assert prompt_template[key]["citations"] == [1]
    assert "Every `text` value must be a non-empty JSON string." in PROMPT
    assert (
        "Every `citations` value must be a JSON array containing one or more "
        "integer paragraph numbers from the transcript."
    ) in PROMPT


def test_task_has_three_samples_and_identical_response_schema() -> None:
    eval_task = structured_transcript_summaries()
    assert [sample.id for sample in eval_task.dataset] == ["AAPL", "MSFT", "GOOG"]
    configured_schema = eval_task.config.response_schema
    assert configured_schema.name == RESPONSE_SCHEMA["name"]
    assert configured_schema.strict is True
    provider_json_schema = configured_schema.json_schema.model_dump(exclude_none=True)
    assert provider_json_schema["required"] == list(CATEGORY_KEYS)
    assert provider_json_schema["additionalProperties"] is False
    assert eval_task.config.max_tokens is None
    assert all(
        sample.metadata["summary_contract"]["json_schema"] == STRUCTURED_SUMMARY_SCHEMA
        for sample in eval_task.dataset
    )


def test_samples_use_complete_frozen_transcripts_and_serializable_metadata() -> None:
    samples = {sample.id: sample for sample in structured_transcript_summaries().dataset}
    for ticker, item in TRANSCRIPTS.items():
        transcript = (DATA_DIR / item["path"]).read_text(encoding="utf-8")
        sample = samples[ticker]
        assert sample.input == f"{PROMPT}\n{transcript}"
        assert sample.metadata["ticker"] == ticker
        assert sample.metadata["source_file"] == item["path"]
        assert sample.metadata["summary_contract"] == SUMMARY_CONTRACT_METADATA
        json.dumps(sample.metadata)


def test_task_construction_is_offline(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(*args: object, **kwargs: object) -> None:
        raise AssertionError(f"network attempted: {args!r} {kwargs!r}")
    monkeypatch.setattr(socket, "create_connection", fail)
    assert len(structured_transcript_summaries().dataset) == 3


def test_valid_response_parses_and_validates() -> None:
    parsed = parse_response(response())
    valid, errors = validate_response(parsed)
    assert valid is True
    assert errors == []
    assert parsed == summary()


@pytest.mark.parametrize(
    "invalid",
    [
        "not json",
        f"```json\n{response()}\n```",
        f"Summary:\n{response()}",
        f"{response()}\nThanks",
    ],
)
def test_malformed_fenced_or_surrounded_json_is_rejected(invalid: str) -> None:
    assert parse_response(invalid) is None


@pytest.mark.parametrize(
    "mutation",
    [
        lambda value: value.pop("outlook"),
        lambda value: value.update({"extra": {"text": "x", "citations": [1]}}),
        lambda value: value["outlook"].update({"extra": True}),
        lambda value: value["outlook"].pop("text"),
        lambda value: value["outlook"].pop("citations"),
        lambda value: value["outlook"].update({"text": ""}),
        lambda value: value["outlook"].update({"text": "   "}),
        lambda value: value["outlook"].update({"citations": []}),
        lambda value: value["outlook"].update({"citations": ["3"]}),
        lambda value: value["outlook"].update({"citations": [True]}),
        lambda value: value["outlook"].update({"citations": [0]}),
        lambda value: value["outlook"].update({"citations": [-1]}),
    ],
)
def test_schema_rejects_missing_extra_empty_and_mistyped_values(mutation) -> None:
    value = summary()
    mutation(value)
    valid, errors = validate_response(value)
    assert valid is False
    assert errors


def test_schema_invalid_response_makes_content_checks_not_evaluable() -> None:
    value = summary()
    value["outlook"]["citations"] = []
    result = evaluate_diagnostics(json.dumps(value), "AAPL", EVIDENCE)
    assert result.values["json_valid"] == 1.0
    assert result.values["schema_valid"] == 0.0
    assert result.parsed_summary is None
    for component in COMPONENT_NAMES[2:]:
        assert result.values[component] == 0.0
        assert result.details[component]["status"] == "not_evaluable"


@pytest.mark.parametrize("key", CATEGORY_KEYS)
def test_content_word_count_includes_every_category(key: str) -> None:
    value = summary(quarterly="Apple", product="one", outlook="two", risk="three")
    value[key]["text"] = "alpha beta gamma"
    expected = sum(len(item["text"].split()) for item in value.values())
    assert count_content_words(value) == expected


def test_word_limit_180_and_181_boundary_is_independent() -> None:
    def with_words(count: int) -> str:
        value = summary(quarterly="Apple", product="word", outlook="word", risk="word")
        value["quarterly_performance"]["text"] = "Apple " + " ".join(["word"] * (count - 4))
        return json.dumps(value)
    at_limit = evaluate_diagnostics(with_words(180), "AAPL", EVIDENCE)
    over_limit = evaluate_diagnostics(with_words(181), "AAPL", EVIDENCE)
    assert at_limit.details["word_limit"]["word_count"] == 180
    assert at_limit.values["word_limit"] == 1.0
    assert over_limit.details["word_limit"]["word_count"] == 181
    assert over_limit.values["word_limit"] == 0.0
    for component in ("json_valid", "schema_valid", "target_identity", "citation_coverage", "citation_existence", "empty_content", "duplicate_content"):
        assert over_limit.values[component] == at_limit.values[component]


@pytest.mark.parametrize(
    ("ticker", "alias"),
    [("AAPL", "Apple"), ("AAPL", "aapl"), ("MSFT", "Microsoft"), ("MSFT", "msft"), ("GOOG", "Alphabet"), ("GOOG", "Google"), ("GOOG", "goog")],
)
def test_target_aliases_are_case_insensitive(ticker: str, alias: str) -> None:
    result = evaluate_diagnostics(response(quarterly=f"{alias} performed well."), ticker, EVIDENCE)
    assert result.values["target_identity"] == 1.0


def test_non_target_alias_and_longer_word_boundaries() -> None:
    non_target = evaluate_diagnostics(response(product="Microsoft grew."), "AAPL", EVIDENCE)
    boundary = evaluate_diagnostics(response(quarterly="Pineapple grew.", product="Microsoftware grew."), "AAPL", EVIDENCE)
    assert non_target.values["target_identity"] == 0.0
    assert boundary.details["target_identity"]["matched_target_aliases"] == []
    assert boundary.details["target_identity"]["matched_non_target_aliases"] == []


def test_duplicate_check_normalizes_whitespace_only() -> None:
    value = summary(outlook="Management expects growth.", risk="Management   expects\n growth.")
    result = evaluate_diagnostics(json.dumps(value), "AAPL", EVIDENCE)
    assert result.values["duplicate_content"] == 0.0
    assert result.details["duplicate_content"]["duplicate_category_pairs"] == [["outlook", "risk_or_uncertainty"]]


def test_multiple_repeated_and_nonexistent_citations() -> None:
    value = summary()
    value["outlook"]["citations"] = [3, 4, 3]
    valid = evaluate_diagnostics(json.dumps(value), "AAPL", EVIDENCE)
    value["outlook"]["citations"] = [3, 999]
    invalid = evaluate_diagnostics(json.dumps(value), "AAPL", EVIDENCE)
    assert valid.values["citation_coverage"] == 1.0
    assert valid.values["citation_existence"] == 1.0
    assert invalid.values["citation_existence"] == 0.0
    assert invalid.details["citation_existence"]["invalid_references"] == [{"category": "outlook", "paragraph": 999}]


@pytest.mark.parametrize(
    ("surface", "paragraph"),
    [
        ("$90B", "The company reported $90B."),
        ("US$ 2.4 trillion", "The market reached US$ 2.4 trillion."),
        ("€500 million", "Revenue was €500 million."),
        ("£20K", "Costs were £20K."),
        ("16%", "Revenue increased 16%."),
        ("March 4", "The product launched March 4."),
        ("2026-03-04", "The product launched 2026-03-04."),
    ],
)
def test_supported_financial_token_forms(surface: str, paragraph: str) -> None:
    result = evaluate_diagnostics(
        response(product=f"The reported value was {surface}."),
        "AAPL",
        {**EVIDENCE, 2: paragraph},
    )
    records = result.details["cited_financial_token_fidelity"]["recognized_tokens"]
    product_records = [record for record in records if record["category"] == "product_or_segment"]
    assert [record["surface"] for record in product_records] == [surface]
    assert product_records[0]["matching_citations"] == [2]


def test_token_matching_normalizes_only_whitespace_and_requires_cited_evidence() -> None:
    whitespace = evaluate_diagnostics(response(product="Services generated $1,234 million."), "AAPL", {**EVIDENCE, 2: "Services generated $1,234   million."})
    wrong_case = evaluate_diagnostics(response(product="Services generated $1,234 Million."), "AAPL", EVIDENCE)
    wrong_citation_value = summary()
    wrong_citation_value["product_or_segment"]["citations"] = [3]
    wrong_citation = evaluate_diagnostics(json.dumps(wrong_citation_value), "AAPL", EVIDENCE)
    assert whitespace.values["cited_financial_token_fidelity"] == 1.0
    assert wrong_case.values["cited_financial_token_fidelity"] == 0.0
    assert wrong_citation.values["cited_financial_token_fidelity"] == 0.0


def test_no_tokens_and_unsupported_numeric_forms_are_not_penalized() -> None:
    result = evaluate_diagnostics(
        response(product="Services grew by fifty basis points in fiscal 2026."),
        "AAPL",
        EVIDENCE,
    )
    records = result.details["cited_financial_token_fidelity"]["recognized_tokens"]
    assert not [record for record in records if record["category"] == "product_or_segment"]
    assert result.values["cited_financial_token_fidelity"] == 1.0


def test_values_and_details_have_only_independent_components() -> None:
    result = evaluate_diagnostics(response(), "AAPL", EVIDENCE)
    assert tuple(result.values) == COMPONENT_NAMES
    assert set(result.details) == set(COMPONENT_NAMES)
    assert not any("aggregate" in key or "quality" in key for key in result.values)


def test_scorer_retains_raw_parsed_source_contract_and_diagnostics() -> None:
    sample = structured_transcript_summaries().dataset[0]
    raw = json.dumps({
        "quarterly_performance": {"text": "Apple reported $109.4 billion in revenue, up 16%.", "citations": [3]},
        "product_or_segment": {"text": "iPhone revenue reached $54.3 billion, up 22%.", "citations": [6]},
        "outlook": {"text": "Management expects continued momentum.", "citations": [25]},
        "risk_or_uncertainty": {"text": "Supply constraints remain a risk.", "citations": [3]},
    })
    state = SimpleNamespace(metadata=sample.metadata, output=SimpleNamespace(completion=raw))
    score = asyncio.run(structured_transcript_summary_scorer()(state, Target("")))
    assert score.answer == raw
    assert score.metadata["raw_response"] == raw
    assert score.metadata["structured_summary"] == json.loads(raw)
    assert score.metadata["source"]["ticker"] == "AAPL"
    assert score.metadata["summary_contract"] == SUMMARY_CONTRACT_METADATA
    assert score.metadata["component_values"] == score.value
    assert set(score.metadata["diagnostics"]) == set(score.value)
    json.dumps(score.metadata)


def test_scorer_registers_one_named_mean_per_component_without_aggregate() -> None:
    metrics = structured_transcript_summary_scorer.__registry_info__.metadata["metrics"]
    assert set(metrics) == set(COMPONENT_NAMES)
    assert all(len(component_metrics) == 1 for component_metrics in metrics.values())
    assert not any("aggregate" in key or "quality" in key for key in metrics)
