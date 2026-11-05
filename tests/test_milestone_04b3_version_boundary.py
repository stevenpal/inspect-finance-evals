import hashlib
import json
from pathlib import Path

from inspect_finance_evals.evals.milestone_04b1_source_supported_baseline_evaluation import (
    BENCHMARK_VERSION as V1_BENCHMARK_VERSION,
    EVALUATOR_RESPONSE_SCHEMA as V1_EVALUATOR_RESPONSE_SCHEMA,
)
from inspect_finance_evals.evals.milestone_04b3_multi_mutation_evaluation import (
    BENCHMARK_ID,
    BENCHMARK_MANIFEST_PATH,
    BENCHMARK_VERSION,
    EVALUATOR_PROTOCOL,
    EVALUATOR_RESPONSE_SCHEMA,
)


V1_DIR = Path(__file__).resolve().parents[1] / "data" / "holistic_summary_benchmark" / "v1"
SOURCE_SUPPORTED_FIXTURES = (
    "aapl_fy2026_q3.json",
    "msft_fy2026_q4.json",
    "goog_fy2026_q2.json",
)


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_benchmark_and_protocol_revision_two_are_distinct_from_revision_one() -> None:
    manifest = json.loads(BENCHMARK_MANIFEST_PATH.read_text(encoding="utf-8"))

    assert BENCHMARK_ID == manifest["benchmark_id"]
    assert BENCHMARK_VERSION == manifest["benchmark_version"] == "2.0.0"
    assert BENCHMARK_VERSION != V1_BENCHMARK_VERSION
    assert EVALUATOR_PROTOCOL == manifest["evaluator_protocol"] == {
        "id": "milestone-04b-holistic-summary-evaluator",
        "revision": "2.0.0",
    }
    assert EVALUATOR_PROTOCOL["revision"] != "1.0.0"


def test_revision_two_preserves_all_source_supported_fixture_bytes() -> None:
    for filename in SOURCE_SUPPORTED_FIXTURES:
        v1_fixture = V1_DIR / "source_supported" / filename
        v2_fixture = BENCHMARK_MANIFEST_PATH.parent / "source_supported" / filename

        assert v1_fixture.read_bytes() == v2_fixture.read_bytes()
        assert _digest(v1_fixture) == _digest(v2_fixture)


def test_protocol_revision_does_not_change_the_locked_response_schema() -> None:
    assert EVALUATOR_RESPONSE_SCHEMA == V1_EVALUATOR_RESPONSE_SCHEMA

