from inspect_finance_evals.evals import milestone_05a_single_tool as m5a


def test_task_is_discoverable_bounded_and_sequential_safe() -> None:
    eval_task = m5a.single_tool_financial_metric()
    assert len(eval_task.dataset) == 3
    assert eval_task.solver.__registry_info__.name.endswith("/run_single_tool_lookup")
    assert eval_task.scorer[0].__registry_info__.name.endswith("/single_tool_lookup_scorer")
    assert eval_task.config.temperature == 0
    assert eval_task.message_limit == 6
    assert eval_task.turn_limit == 2
    assert eval_task.token_limit == 4096
    assert eval_task.config.response_schema is None
    assert m5a.RESPONSE_SCHEMA["json_schema"]["required"] == ["value"]
    assert m5a.RESPONSE_SCHEMA["json_schema"]["additionalProperties"] is False
