import inspect
from typing import Any

from app.agent.tool_registry import ToolRegistry


class AgentBrain:

    def __init__(
        self,
        registry: ToolRegistry,
        model: Any,
        max_steps: int = 5,
    ):
        self.registry = registry
        self.model = model
        self.max_steps = max_steps

    async def _ask_model(self, messages):
        result = self.model(
            messages=messages,
            tools=self.registry.get_tool_definitions(),
        )

        if inspect.isawaitable(result):
            result = await result

        return result

    async def run(self, user_instruction: str):

        messages = [
            {
                "role": "system",
                "content": (
                    "You are an intelligent business email agent. "
                    "Use available tools when necessary. "
                    "Never claim an action succeeded unless its "
                    "tool result confirms it. "
                    "Return either a tool_call or final response."
                ),
            },
            {
                "role": "user",
                "content": user_instruction,
            },
        ]

        execution_history = []

        for step in range(1, self.max_steps + 1):

            decision = await self._ask_model(messages)

            if not isinstance(decision, dict):
                return {
                    "success": False,
                    "error": "Invalid model response",
                    "history": execution_history,
                }

            decision_type = decision.get("type")

            # Model has completed the task
            if decision_type == "final":
                return {
                    "success": True,
                    "response": decision.get("content", ""),
                    "steps": step,
                    "history": execution_history,
                }

            # Model wants to use a tool
            if decision_type == "tool_call":

                tool_name = decision.get("name")
                arguments = decision.get("arguments", {})

                if not isinstance(arguments, dict):
                    return {
                        "success": False,
                        "error": "Invalid tool arguments",
                        "history": execution_history,
                    }

                try:
                    result = await self.registry.execute(
                        tool_name,
                        arguments,
                    )

                    execution_history.append({
                        "step": step,
                        "tool": tool_name,
                        "success": True,
                        "result": result["result"],
                    })

                    messages.append({
                        "role": "assistant",
                        "content": (
                            f"Calling tool: {tool_name}; "
                            f"arguments: {arguments}"
                        ),
                    })

                    messages.append({
                        "role": "tool",
                        "content": str(result["result"]),
                    })

                except Exception as exc:

                    execution_history.append({
                        "step": step,
                        "tool": tool_name,
                        "success": False,
                        "error": str(exc),
                    })

                    messages.append({
                        "role": "tool",
                        "content": f"Tool execution failed: {exc}",
                    })

                continue

            return {
                "success": False,
                "error": "Unknown model decision type",
                "history": execution_history,
            }

        return {
            "success": False,
            "error": "Maximum agent steps reached",
            "history": execution_history,
        }
