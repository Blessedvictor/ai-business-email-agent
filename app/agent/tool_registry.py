from typing import Callable, Any
import inspect


class ToolRegistry:

    def __init__(self):
        self.tools = {}

    def register(
        self,
        name: str,
        description: str,
        parameters: dict,
        function: Callable,
    ):
        if name in self.tools:
            raise ValueError(f"Tool already registered: {name}")

        self.tools[name] = {
            "name": name,
            "description": description,
            "parameters": parameters,
            "function": function,
        }

    def get_tool_definitions(self) -> list:
        """Return tool descriptions for an LLM."""

        return [
            {
                "name": tool["name"],
                "description": tool["description"],
                "parameters": tool["parameters"],
            }
            for tool in self.tools.values()
        ]

    async def execute(
        self,
        name: str,
        arguments: dict[str, Any],
    ):

        if name not in self.tools:
            raise ValueError(f"Unknown tool: {name}")

        function = self.tools[name]["function"]

        result = function(**arguments)

        if inspect.isawaitable(result):
            result = await result

        return {
            "tool": name,
            "success": True,
            "result": result,
        }
