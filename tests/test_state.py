from app.agent.state import AgentStateManager


def test_agent_state():
    manager = AgentStateManager("data/test_agent_state.db")

    run = manager.create_run(
        "Process customer emails and identify urgent requests"
    )

    run_id = run["run_id"]

    manager.update_run(
        run_id,
        status="running",
        current_task="Analyze incoming emails",
        current_step="Email classification"
    )

    manager.add_event(
        run_id,
        "Email classification started"
    )

    manager.update_run(
        run_id,
        completed_actions=["classified_email_001"],
        status="paused"
    )

    recovered = manager.get_run(run_id)

    assert recovered["status"] == "paused"
    assert recovered["can_resume"] is True
    assert "classified_email_001" in recovered["completed_actions"]
    assert len(recovered["execution_history"]) == 1

    print("Agent State Manager test passed!")
    print(recovered)


if __name__ == "__main__":
    test_agent_state()
