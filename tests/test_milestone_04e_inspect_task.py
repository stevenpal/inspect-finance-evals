from inspect_finance_evals.evals import milestone_04e_multi_company_news_qag as qag


def test_task_is_discoverable_and_sequential_safe() -> None:
    eval_task = qag.multi_company_news_qag()
    assert len(eval_task.dataset) == 3
    assert eval_task.solver.__registry_info__.name.endswith("/run_multi_company_news_qag")
    assert eval_task.scorer[0].__registry_info__.name.endswith("/multi_company_news_qag_scorer")
    assert eval_task.config.temperature == 0
