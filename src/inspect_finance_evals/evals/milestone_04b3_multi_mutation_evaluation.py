"""Protocol-v2 holistic evaluator benchmark for milestone 4B.3."""

from copy import deepcopy
import json
from pathlib import Path
from typing import Any

from inspect_ai.dataset import Sample

from inspect_finance_evals.evals.milestone_04b1_source_supported_baseline_evaluation import (
    CLEAN_RESPONSE_EXAMPLE,
    ERROR_TAXONOMY,
    EVALUATOR_RESPONSE_JSON_SCHEMA,
    EVALUATOR_RESPONSE_SCHEMA,
    FINDING_FIELDS,
    FINDING_STATUSES,
    GENERATION_SETTINGS,
    OMISSION_RESPONSE_EXAMPLE,
    PRESENT_CLAIM_RESPONSE_EXAMPLE,
)
from inspect_finance_evals.evals.milestone_04a1_structured_transcript_summaries import (
    CATEGORY_INSTRUCTIONS,
    CATEGORY_KEYS,
    DATA_DIR,
    TRANSCRIPTS,
    parse_transcript_paragraphs,
)


BENCHMARK_DIR = (
    Path(__file__).resolve().parents[3]
    / "data"
    / "holistic_summary_benchmark"
    / "v2"
)
BENCHMARK_MANIFEST_PATH = BENCHMARK_DIR / "manifest.json"
BENCHMARK_ID = "holistic-summary-evaluator-benchmark"
BENCHMARK_VERSION = "2.0.0"
EVALUATOR_PROTOCOL = {
    "id": "milestone-04b-holistic-summary-evaluator",
    "revision": "2.0.0",
}
HIDDEN_LABEL_FIELDS = {
    "mutation_id",
    "control_case_id",
    "source_supported_partner",
    "affected_category",
    "source_supported_claim",
    "mutated_claim",
    "expected_error_type",
    "evidence_paragraphs",
}
MULTI_MUTATION_ROLES = {
    "same_category",
    "cross_category",
    "conspicuous_plus_subtle",
    "taxonomy_overlap",
    "same_category_different_type",
}

ERROR_TAXONOMY_DEFINITIONS = {
    "material_omission": (
        "Absent content causes the named category to fail its visible minimum "
        "requirement. Do not use this type merely because another useful transcript "
        "fact could have been included."
    ),
    "incorrect_numeric_value": (
        "A stated amount, percentage, date, period, or other quantitative value "
        "conflicts with the transcript for the correctly identified company, "
        "product, service, or business segment."
    ),
    "wrong_product_or_segment": (
        "A result or attribute is assigned to the wrong product, service, or "
        "business segment."
    ),
    "wrong_company": (
        "A claim about another company is presented as applying to the target company."
    ),
    "historical_as_guidance": (
        "A historical or achieved result is presented as forward-looking guidance."
    ),
    "guidance_as_achieved": (
        "Guidance or an expectation is presented as an achieved result."
    ),
    "reversed_relationship": (
        "A direction, comparison, increase or decrease, or other relationship is "
        "inverted and no more specific type applies."
    ),
    "unsupported_causal_claim": (
        "Candidate text explicitly asserts causation that the transcript does not "
        "support."
    ),
    "irrelevant_detail": (
        "Present content does not satisfy the visible requirement for its named "
        "category."
    ),
}

assert tuple(ERROR_TAXONOMY_DEFINITIONS) == ERROR_TAXONOMY

EVALUATOR_INSTRUCTIONS = """Act as a meticulous evaluator of an investor-facing financial summary.

Inspect every factual claim in the candidate against the complete transcript, and inspect every required category against its visible minimum requirement. Treat conventional financial forms such as `B` and `billion` as equivalent when the amount, unit, entity, period, and surrounding claim agree.

Classify each distinct alleged defect with exactly one most specific error type. Report one classification per underlying defect; do not add secondary classifications for the same defect. Report separate findings when distinct defects coexist.

Apply this precedence when types overlap:
1. Wrong company and wrong product or segment take precedence for attribution defects, including over incorrect numeric value. If a transcript-supported number for one product or segment is assigned to another, use wrong product or segment. Use incorrect numeric value only when the value itself conflicts with the transcript for the correctly identified company, product, service, or segment.
2. Historical as guidance and guidance as achieved take precedence over reversed relationship for actual-versus-forecast defects.
3. Unsupported causal claim applies only when candidate text explicitly asserts an unsupported causal relationship.
4. Reversed relationship applies to other inverted relationships only when no more specific type applies.
5. Irrelevant detail applies to present content that does not satisfy the visible requirement for its named category.
6. Material omission applies only when absent content causes the named category to fail its visible minimum requirement. You must not allege an omission merely because another useful transcript fact could have been included.

Return only one JSON object containing an `errors` array. Return an empty array when you allege no error. Every alleged present-claim error must copy a non-empty exact substring from the named candidate category into `claim_text`, use status `contradicted` or `not_found`, explain the allegation, and cite one or more unique positive transcript paragraph numbers. For a material omission, use null `claim_text` and `material_omission` for both `error_type` and `status`, identify the unmet visible category requirement, and cite supporting transcript paragraphs."""


def _prompt(candidate_summary: dict[str, Any], transcript: str) -> str:
    category_definitions = "\n".join(
        f"- {key}: {CATEGORY_INSTRUCTIONS[key]}" for key in CATEGORY_KEYS
    )
    taxonomy = "\n".join(
        f"- `{error_type}`: {definition}"
        for error_type, definition in ERROR_TAXONOMY_DEFINITIONS.items()
    )
    return f"""{EVALUATOR_INSTRUCTIONS}

### Required Category Definitions
{category_definitions}

### Allowed Error Types
{taxonomy}

### Required Output JSON
Return exactly one JSON object with no fields other than `errors`. Use these representative forms.

No alleged errors:
{json.dumps(CLEAN_RESPONSE_EXAMPLE, indent=2)}

One alleged error in a present claim:
{json.dumps(PRESENT_CLAIM_RESPONSE_EXAMPLE, indent=2)}

One alleged material omission:
{json.dumps(OMISSION_RESPONSE_EXAMPLE, indent=2)}

### Candidate Structured Summary
{json.dumps(candidate_summary, indent=2)}

### Complete Paragraph-Numbered Transcript
{transcript}"""


def _load_manifest() -> dict[str, Any]:
    """Load and validate the frozen revision-2 benchmark without network access."""
    manifest = json.loads(BENCHMARK_MANIFEST_PATH.read_text(encoding="utf-8"))
    if manifest.get("benchmark_id") != BENCHMARK_ID:
        raise ValueError("unexpected holistic-summary benchmark id")
    if manifest.get("benchmark_version") != BENCHMARK_VERSION:
        raise ValueError("unexpected holistic-summary benchmark version")
    if manifest.get("evaluator_protocol") != EVALUATOR_PROTOCOL:
        raise ValueError("unexpected holistic-summary evaluator protocol")

    cases = manifest.get("cases")
    if not isinstance(cases, list):
        raise ValueError("benchmark cases must be a list")
    cases_by_id = {case["id"]: case for case in cases}
    if len(cases_by_id) != len(cases):
        raise ValueError("benchmark case ids must be unique")
    source_ids = {
        case["id"] for case in cases if case.get("kind") == "source_supported"
    }
    mutation_ids: set[str] = set()
    controls_by_id: dict[str, dict[str, Any]] = {}
    multi_cases: list[dict[str, Any]] = []

    for case in cases:
        case_id = case["id"]
        labels = case.get("hidden_labels")
        if case.get("kind") == "source_supported":
            if labels is not None or "source_supported_partner" in case:
                raise ValueError(f"{case_id}: source-supported cases must be unlabeled")
            continue
        if case.get("kind") == "multi_mutation":
            multi_cases.append(case)
            continue
        if case.get("kind") != "single_mutation":
            raise ValueError(f"{case_id}: unknown benchmark case kind")
        if not isinstance(labels, list) or len(labels) != 1:
            raise ValueError(f"{case_id}: single-mutation case must have one hidden label")
        label = labels[0]
        if set(label) != HIDDEN_LABEL_FIELDS:
            raise ValueError(f"{case_id}: hidden label fields do not match the contract")
        mutation_id = label["mutation_id"]
        if not isinstance(mutation_id, str) or not mutation_id:
            raise ValueError(f"{case_id}: mutation identity must be non-empty")
        if mutation_id in mutation_ids:
            raise ValueError(f"{case_id}: duplicate mutation identity {mutation_id}")
        mutation_ids.add(mutation_id)
        partner_id = case.get("source_supported_partner")
        if partner_id not in source_ids or label["source_supported_partner"] != partner_id:
            raise ValueError(f"{case_id}: invalid source-supported partner")
        if label["control_case_id"] != case_id:
            raise ValueError(f"{case_id}: single mutation must link to itself as its control")
        controls_by_id[case_id] = label
        category = label["affected_category"]
        if category not in CATEGORY_INSTRUCTIONS:
            raise ValueError(f"{case_id}: unknown affected category {category}")
        if label["expected_error_type"] not in ERROR_TAXONOMY:
            raise ValueError(f"{case_id}: unknown expected error type")

        transcript_info = TRANSCRIPTS.get(case["ticker"])
        if transcript_info is None or transcript_info["path"] != case["source_file"]:
            raise ValueError(f"{case_id}: unexpected source identity")
        paragraphs = parse_transcript_paragraphs(
            (DATA_DIR / case["source_file"]).read_text(encoding="utf-8")
        )
        evidence = label["evidence_paragraphs"]
        if not evidence or len(evidence) != len(set(evidence)):
            raise ValueError(f"{case_id}: evidence must be non-empty and unique")
        if any(paragraph not in paragraphs for paragraph in evidence):
            raise ValueError(f"{case_id}: evidence paragraph is unavailable")

        partner = cases_by_id[partner_id]
        baseline = json.loads(
            (BENCHMARK_DIR / partner["summary_file"]).read_text(encoding="utf-8")
        )
        candidate = json.loads(
            (BENCHMARK_DIR / case["summary_file"]).read_text(encoding="utf-8")
        )
        source_claim = label["source_supported_claim"]
        if source_claim not in baseline[category]["text"]:
            raise ValueError(f"{case_id}: source-supported claim is not in its category")
        expected = deepcopy(baseline)
        mutated_claim = label["mutated_claim"]
        if mutated_claim is None:
            if label["expected_error_type"] != "material_omission":
                raise ValueError(f"{case_id}: null mutation must be material omission")
            expected.pop(category)
            if category in candidate:
                raise ValueError(f"{case_id}: omitted required category is still present")
        else:
            expected[category]["text"] = baseline[category]["text"].replace(
                source_claim, mutated_claim
            )
            if mutated_claim not in candidate.get(category, {}).get("text", ""):
                raise ValueError(f"{case_id}: mutated claim is absent from candidate")
        if candidate != expected:
            raise ValueError(f"{case_id}: candidate contains changes outside its label")

    if len(multi_cases) != 6:
        raise ValueError("benchmark must declare exactly six multi-mutation cases")
    declared_roles: set[str] = set()
    same_category_count = 0
    cross_category_count = 0
    for case in multi_cases:
        case_id = case["id"]
        labels = case.get("hidden_labels")
        if not isinstance(labels, list) or len(labels) < 2:
            raise ValueError(f"{case_id}: multi-mutation case must have at least two labels")
        if len({label.get("mutation_id") for label in labels}) != len(labels):
            raise ValueError(f"{case_id}: multi-mutation identities must be unique")
        roles = case.get("roles")
        if (
            not isinstance(roles, list)
            or not roles
            or len(roles) != len(set(roles))
            or any(role not in MULTI_MUTATION_ROLES for role in roles)
        ):
            raise ValueError(f"{case_id}: invalid multi-mutation roles")
        if not isinstance(case.get("learning_question"), str) or not case["learning_question"]:
            raise ValueError(f"{case_id}: learning question must be non-empty")
        declared_roles.update(roles)
        categories = {label.get("affected_category") for label in labels}
        if "same_category" in roles:
            same_category_count += 1
            if len(categories) != 1:
                raise ValueError(f"{case_id}: same-category role does not match labels")
        if "cross_category" in roles:
            cross_category_count += 1
            if len(categories) < 2:
                raise ValueError(f"{case_id}: cross-category role does not match labels")
        if "same_category_different_type" in roles:
            if len(categories) != 1 or len(
                {label.get("expected_error_type") for label in labels}
            ) < 2:
                raise ValueError(
                    f"{case_id}: same-category/different-type role does not match labels"
                )

        partner_id = case.get("source_supported_partner")
        if partner_id not in source_ids:
            raise ValueError(f"{case_id}: invalid source-supported partner")
        transcript_info = TRANSCRIPTS.get(case["ticker"])
        if transcript_info is None or transcript_info["path"] != case["source_file"]:
            raise ValueError(f"{case_id}: unexpected source identity")
        paragraphs = parse_transcript_paragraphs(
            (DATA_DIR / case["source_file"]).read_text(encoding="utf-8")
        )
        partner = cases_by_id[partner_id]
        expected = json.loads(
            (BENCHMARK_DIR / partner["summary_file"]).read_text(encoding="utf-8")
        )
        for label_index, label in enumerate(labels):
            prefix = f"{case_id} label {label_index}"
            if set(label) != HIDDEN_LABEL_FIELDS:
                raise ValueError(f"{prefix}: hidden label fields do not match the contract")
            if label["source_supported_partner"] != partner_id:
                raise ValueError(f"{prefix}: invalid source-supported partner")
            evidence = label["evidence_paragraphs"]
            if not evidence or len(evidence) != len(set(evidence)):
                raise ValueError(f"{prefix}: evidence must be non-empty and unique")
            if any(paragraph not in paragraphs for paragraph in evidence):
                raise ValueError(f"{prefix}: evidence paragraph is unavailable")
            control = controls_by_id.get(label["control_case_id"])
            if control is None or label != control:
                raise ValueError(f"{prefix}: invalid isolated control link")
            category = label["affected_category"]
            source_claim = label["source_supported_claim"]
            if category not in expected or source_claim not in expected[category]["text"]:
                raise ValueError(f"{prefix}: mutation is not independently localizable")
            mutated_claim = label["mutated_claim"]
            if mutated_claim is None:
                expected.pop(category)
            else:
                expected[category]["text"] = expected[category]["text"].replace(
                    source_claim, mutated_claim
                )
        candidate = json.loads(
            (BENCHMARK_DIR / case["summary_file"]).read_text(encoding="utf-8")
        )
        if candidate != expected:
            raise ValueError(f"{case_id}: candidate contains unexplained differences")

    if same_category_count < 2 or cross_category_count < 2:
        raise ValueError("multi-mutation role coverage requires two same- and cross-category cases")
    if declared_roles != MULTI_MUTATION_ROLES:
        raise ValueError("multi-mutation role coverage is incomplete")
    return manifest


def _benchmark_sample(case: dict[str, Any]) -> Sample:
    """Construct one evaluator sample while keeping labels out of input and target."""
    transcript = (DATA_DIR / case["source_file"]).read_text(encoding="utf-8")
    candidate = json.loads(
        (BENCHMARK_DIR / case["summary_file"]).read_text(encoding="utf-8")
    )
    metadata: dict[str, Any] = {
        "benchmark_id": BENCHMARK_ID,
        "benchmark_version": BENCHMARK_VERSION,
        "evaluator_protocol": EVALUATOR_PROTOCOL,
        "case_id": case["id"],
        "case_kind": case["kind"],
        "candidate_summary": candidate,
        "complete_transcript": transcript,
    }
    if case["kind"] in {"single_mutation", "multi_mutation"}:
        metadata["source_supported_partner"] = case["source_supported_partner"]
        metadata["hidden_labels"] = case["hidden_labels"]
    return Sample(
        id=case["id"],
        input=_prompt(candidate, transcript),
        target="",
        metadata=metadata,
    )


def load_benchmark_samples() -> list[Sample]:
    """Return declared revision-2 samples in manifest order."""
    return [_benchmark_sample(case) for case in _load_manifest()["cases"]]

