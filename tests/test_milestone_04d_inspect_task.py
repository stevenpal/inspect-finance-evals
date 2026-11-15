from inspect_finance_evals.evals import milestone_04d_model_generated_summary_qag as qag


def test_task_is_discoverable_and_sequential_safe() -> None:
    eval_task = qag.model_generated_summary_qag()
    assert len(eval_task.dataset) == 3
    assert eval_task.solver.__registry_info__.name.endswith("/run_model_generated_summary_qag")
    assert eval_task.scorer[0].__registry_info__.name.endswith("/model_generated_summary_qag_scorer")
    assert eval_task.config.temperature == 0
