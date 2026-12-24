import asyncio

from app.agent.tool_registry import ToolRegistry


async def main():

    registry = ToolRegistry()

    async def search_emails(query: str):
        return {
            "query": query,
            "emails_found": 3,
        }

    registry.register(
        name="search_emails",
        description="Search business emails using a query.",
        parameters={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The email search query"
                }
            },
            "required": ["query"],
            "additionalProperties": False
        },
        function=search_emails,
    )

    print("AVAILABLE TOOLS:")
    print(registry.get_tool_definitions())

    print("\nTOOL EXECUTION:")
    result = await registry.execute(
        "search_emails",
        {"query": "unanswered customer complaints"}
    )

    print(result)


if __name__ == "__main__":
    asyncio.run(main())
