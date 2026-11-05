"""Protocol-v2 holistic evaluator benchmark for milestone 4B.3."""

import json
from pathlib import Path
from typing import Any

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

