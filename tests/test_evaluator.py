from app.agent.evaluator import AgentEvaluator


evaluator = AgentEvaluator()

# Simulate an email agent completing a task
report = evaluator.evaluate(
    task_completed=True,
    correct_tool=True,
    accurate_result=True,
    action_verified=True,
    notes="Customer email successfully processed."
)

print("\nAGENT EVALUATION REPORT")
print(report)

# Simulate an unsuccessful task
failed_report = evaluator.evaluate(
    task_completed=True,
    correct_tool=True,
    accurate_result=False,
    action_verified=False,
    notes="Email result could not be verified."
)

print("\nFAILED EXECUTION REPORT")
print(failed_report)
