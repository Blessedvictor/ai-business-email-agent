import asyncio

from app.agent.reliability import AgentReliabilityEngine


async def main():
    engine = AgentReliabilityEngine(max_attempts=3)

    async def action():
        return {"email_id": 101, "status": "sent"}

    async def verify(result):
        return result["status"] == "sent"

    result = await engine.run(
        action=action,
        verify=verify,
    )

    print(result)


asyncio.run(main())
