from typing import Any


class AgentEvaluator:
    """
    Evaluates agent task execution using measurable criteria.
    """

    WEIGHTS = {
        "task_completed": 30,
        "correct_tool": 20,
        "accurate_result": 25,
        "action_verified": 25,
    }

    def evaluate(
        self,
        task_completed: bool,
        correct_tool: bool,
        accurate_result: bool,
        action_verified: bool,
        notes: str = "",
    ) -> dict[str, Any]:

        results = {
            "task_completed": task_completed,
            "correct_tool": correct_tool,
            "accurate_result": accurate_result,
            "action_verified": action_verified,
        }

        score = sum(
            self.WEIGHTS[key]
            for key, passed in results.items()
            if passed
        )

        return {
            "score": score,
            "passed": score >= 80,
            "criteria": results,
            "weights": self.WEIGHTS,
            "notes": notes,
        }
