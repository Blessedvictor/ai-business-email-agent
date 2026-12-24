from typing import Any
import uuid


class AgentPlanner:

    def create_plan(
        self,
        objective: str,
        tasks: list[dict[str, Any]],
    ) -> dict[str, Any]:

        if not objective.strip():
            raise ValueError("Objective cannot be empty.")

        if not tasks:
            raise ValueError("A plan must contain tasks.")

        plan_id = str(uuid.uuid4())

        planned_tasks = []

        for index, task in enumerate(tasks, start=1):

            if "name" not in task or "description" not in task:
                raise ValueError(
                    "Each task requires a name and description."
                )

            planned_tasks.append({
                "task_id": index,
                "name": task["name"],
                "description": task["description"],
                "status": "pending",
                "dependencies": task.get("dependencies", []),
            })

        return {
            "plan_id": plan_id,
            "objective": objective,
            "status": "created",
            "total_tasks": len(planned_tasks),
            "tasks": planned_tasks,
        }

    def update_task(
        self,
        plan: dict,
        task_id: int,
        status: str,
    ):

        allowed_statuses = [
            "pending",
            "running",
            "completed",
            "failed",
        ]

        if status not in allowed_statuses:
            raise ValueError("Invalid task status.")

        task = next(
            (
                item for item in plan["tasks"]
                if item["task_id"] == task_id
            ),
            None,
        )

        if task is None:
            raise ValueError("Task not found.")

        task["status"] = status

        if all(
            item["status"] == "completed"
            for item in plan["tasks"]
        ):
            plan["status"] = "completed"
        elif any(
            item["status"] == "failed"
            for item in plan["tasks"]
        ):
            plan["status"] = "failed"
        else:
            plan["status"] = "in_progress"

        return plan
