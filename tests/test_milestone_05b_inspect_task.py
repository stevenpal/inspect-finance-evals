from inspect_ai.tool._tool_def import ToolDef

from inspect_finance_evals.evals import milestone_05b_tool_selection as m5b


def test_task_is_independent_bounded_and_unconstrained() -> None:
    eval_task = m5b.tool_selection_financial_agent()
    assert len(eval_task.dataset) == 15
    assert eval_task.config.temperature == 0
    assert eval_task.config.response_schema is None
    assert eval_task.message_limit == 16 and eval_task.turn_limit == 5 and eval_task.token_limit == 8192
    assert eval_task.solver.__registry_info__.name.endswith("/run_tool_selection")
    assert eval_task.scorer[0].__registry_info__.name.endswith("/tool_selection_scorer")
    assert [ToolDef(factory()).name for factory in
            (m5b.get_financial_metric, m5b.get_company_profile, m5b.get_market_price)] == list(m5b.TOOL_NAMES)
