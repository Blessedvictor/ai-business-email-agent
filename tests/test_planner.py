from app.agent.planner import AgentPlanner


planner = AgentPlanner()

plan = planner.create_plan(
    objective="Process unanswered customer complaints",
    tasks=[
        {
            "name": "Search emails",
            "description": "Find unanswered customer complaints",
        },
        {
            "name": "Classify complaints",
            "description": "Identify urgency and customer intent",
            "dependencies": [1],
        },
        {
            "name": "Prepare responses",
            "description": "Draft appropriate customer replies",
            "dependencies": [2],
        },
        {
            "name": "Request approval",
            "description": "Submit drafts for human approval",
            "dependencies": [3],
        },
    ],
)

print("INITIAL PLAN:")
print(plan)

planner.update_task(plan, 1, "completed")

print("\nUPDATED PLAN:")
print(plan)
