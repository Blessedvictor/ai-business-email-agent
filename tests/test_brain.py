import asyncio

from app.agent.brain import AgentBrain
from app.agent.tool_registry import ToolRegistry


async def main():

    registry = ToolRegistry()

    async def search_emails(query: str):
        return {
            "emails_found": 3,
            "query": query,
            "results": [
                "Customer complaint A",
                "Customer complaint B",
                "Customer complaint C",
            ],
        }

    registry.register(
        name="search_emails",
        description="Search business emails",
        parameters={
            "type": "object",
            "properties": {
                "query": {"type": "string"}
            },
            "required": ["query"],
            "additionalProperties": False,
        },
        function=search_emails,
    )

    # Simulate an LLM making decisions
    decisions = [
        {
            "type": "tool_call",
            "name": "search_emails",
            "arguments": {
                "query": "unanswered customer complaints"
            },
        },
        {
            "type": "final",
            "content": (
                "I found three customer complaints. "
                "They are ready for review."
            ),
        },
    ]

    async def fake_model(messages, tools):
        return decisions.pop(0)

    brain = AgentBrain(
        registry=registry,
        model=fake_model,
        max_steps=5,
    )

    result = await brain.run(
        "Find unanswered customer complaints."
    )

    print("\nAGENT BRAIN RESULT")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
