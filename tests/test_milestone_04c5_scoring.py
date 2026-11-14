from copy import deepcopy

from inspect_finance_evals.evals import milestone_04c5_end_to_end_qag as qag


def _trial(answer=None, *, evaluable=True, runtime_error=None):
    return {
        "predicted_answer": answer,
        "evaluable": evaluable,
        "runtime_error": runtime_error,
        "elapsed_seconds": 1.0,
    }


def _path(path, pairs):
    propositions = []
    for index, (source_answer, summary_answer) in enumerate(pairs):
        propositions.append(
            {
                "question": {
                    "proposition": f"Fact {index}",
                    "category": "quarterly_performance",
                    **({"materiality": "critical"} if path == "coverage" else {}),
                },
                "trials": {
                    "source": _trial(source_answer, evaluable=source_answer is not None),
                    "summary": _trial(summary_answer, evaluable=summary_answer is not None),
                },
            }
        )
    return {
        "path": path,
        "generation": {"runtime_error": None, "elapsed_seconds": 1.0},
        "inventory": {
            "generated_count": len(pairs),
            "usable_count": len(pairs),
            "exclusions": [],
        },
        "propositions": propositions,
        "elapsed_seconds": 5.0,
    }


def test_coverage_uses_paired_intersection_and_reports_contamination() -> None:
    report = qag.aggregate_qag_path(
        _path("coverage", [("yes", "yes"), ("yes", "idk"), ("yes", "no"), ("no", "yes"), (None, "yes")])
    )
    assert report["coverage"] == {"numerator": 1, "denominator": 3, "value": 1 / 3}
    assert report["outcomes"]["covered"]["numerator"] == 1
    assert report["outcomes"]["omitted"]["numerator"] == 1
    assert report["outcomes"]["contradicted"]["numerator"] == 1
    assert report["generating_context_yes_rate"] == {
        "numerator": 3,
        "denominator": 5,
        "value": 0.6,
    }
    assert report["counts"]["non_evaluable_generating_context"] == 1


def test_alignment_uses_paired_intersection_and_zero_denominator_is_unavailable() -> None:
    report = qag.aggregate_qag_path(
        _path("alignment", [("yes", "yes"), ("idk", "yes"), ("no", "yes"), ("yes", "no")])
    )
    assert report["alignment"] == {"numerator": 1, "denominator": 3, "value": 1 / 3}
    assert report["outcomes"]["supported"]["numerator"] == 1
    assert report["outcomes"]["unsupported"]["numerator"] == 1
    assert report["outcomes"]["contradicted"]["numerator"] == 1
    empty = qag.aggregate_qag_path(_path("alignment", [("yes", "no"), ("yes", "idk")]))
    assert empty["alignment"] == {"numerator": 0, "denominator": 0, "value": None}


def test_requested_strata_are_reconstructable_from_proposition_records() -> None:
    execution = {
        "paths": {
            "coverage": _path("coverage", [("yes", "yes")]),
            "alignment": _path("alignment", [("yes", "yes")]),
        },
        "elapsed_seconds": 10.0,
    }
    records = [
        {
            "ticker": "AAPL",
            "models": {
                "generator": {"resolved": "mock/generator"},
                "answerer": {"resolved": "mock/answerer"},
            },
            "execution": deepcopy(execution),
        }
    ]
    strata = qag.aggregate_end_to_end_reporting(records)
    assert strata["ticker"]["AAPL"]["record_count"] == 2
    assert strata["path"]["coverage"]["record_count"] == 1
    assert strata["category"]["quarterly_performance"]["record_count"] == 2
    assert strata["materiality"]["critical"]["record_count"] == 1
    assert strata["answer_outcome"]["yes"]["record_count"] == 4


def test_model_roles_default_and_override(monkeypatch) -> None:
    task_model = object()
    resolved = {"gen": object(), "ans": object()}
    monkeypatch.setattr(qag, "get_model", lambda name: resolved[name])
    generator, answerer, roles = qag.resolve_model_roles(task_model, None, None)
    assert generator is task_model and answerer is task_model
    assert roles["generator"]["requested"] is None
    generator, answerer, roles = qag.resolve_model_roles(task_model, "gen", "ans")
    assert generator is resolved["gen"] and answerer is resolved["ans"]
    assert roles["generator"]["requested"] == "gen"
    assert roles["answerer"]["requested"] == "ans"
