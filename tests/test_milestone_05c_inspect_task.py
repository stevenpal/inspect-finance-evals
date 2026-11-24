from inspect_ai.tool._tool_def import ToolDef

from inspect_finance_evals.evals import milestone_05c_multiple_retrieval as m5c


def test_task_is_independent_bounded_and_unconstrained() -> None:
    eval_task = m5c.multiple_retrieval_financial_agent()
    assert len(eval_task.dataset) == 12
    assert eval_task.config.temperature == 0
    assert eval_task.config.response_schema is None
    assert eval_task.message_limit == 32 and eval_task.turn_limit == 7 and eval_task.token_limit == 16384
    assert eval_task.solver.__registry_info__.name.endswith("/run_multiple_retrieval")
    assert eval_task.scorer[0].__registry_info__.name.endswith("/multiple_retrieval_scorer")
    assert [ToolDef(factory()).name for factory in
            (m5c.get_financial_metric, m5c.get_company_profile, m5c.get_market_price)] == list(m5c.TOOL_NAMES)


def test_score_metadata_contract_contains_reconstruction_inputs() -> None:
    sample = m5c.load_samples()[0]
    for key in ("case_id", "group", "expected_requests", "minimum_calls", "minimum_call_count",
                "expected_results", "fixture_version", "source_identities", "budgets"):
        assert key in sample.metadata
    assert set(m5c.COMPONENT_NAMES) >= {
        "required_evidence_recall", "retrieved_evidence_precision", "required_result_recall",
        "returned_result_precision", "association_correct", "grounded", "task_complete"}
