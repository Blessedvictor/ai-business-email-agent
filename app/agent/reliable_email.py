from typing import Any, Callable
import inspect

from app.agent.reliability import AgentReliabilityEngine


async def call_function(function: Callable, *args, **kwargs):
    """Support both synchronous and asynchronous functions."""
    result = function(*args, **kwargs)

    if inspect.isawaitable(result):
        result = await result

    return result


class ReliableEmailActions:

    def __init__(
        self,
        send_email: Callable,
        get_email: Callable,
    ):
        self.send_email = send_email
        self.get_email = get_email
        self.engine = AgentReliabilityEngine(max_attempts=3)

    async def send_and_verify(self, email_data: dict[str, Any]):

        sent_email = None

        async def action():
            nonlocal sent_email

            sent_email = await call_function(
                self.send_email,
                email_data,
            )

            return sent_email

        async def verify(result):

            if not isinstance(result, dict):
                return False

            email_id = result.get("id")

            if email_id is None:
                return False

            saved_email = await call_function(
                self.get_email,
                email_id,
            )

            if not isinstance(saved_email, dict):
                return False

            return (
                saved_email.get("id") == email_id
                and saved_email.get("status") == "sent"
            )

        return await self.engine.run(
            action=action,
            verify=verify,
        )
