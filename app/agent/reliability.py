from typing import Any, Callable


class AgentReliabilityEngine:
    """
    Executes an agent action, verifies its result,
    and attempts recovery when verification fails.
    """

    def __init__(self, max_attempts: int = 3):
        self.max_attempts = max_attempts

    async def run(
        self,
        action: Callable,
        verify: Callable,
        recover: Callable | None = None,
    ) -> dict[str, Any]:

        attempts = 0
        errors = []
        last_result = None

        while attempts < self.max_attempts:
            attempts += 1

            try:
                # Step 1: Execute the action
                last_result = await action()

                # Step 2: Verify the result
                verification = await verify(last_result)

                if verification:
                    return {
                        "success": True,
                        "attempts": attempts,
                        "result": last_result,
                        "verified": True,
                        "errors": errors,
                    }

                errors.append(
                    f"Attempt {attempts}: Verification failed"
                )

            except Exception as exc:
                errors.append(
                    f"Attempt {attempts}: {str(exc)}"
                )

            # Step 3: Recover if a recovery function exists
            if recover is not None:
                try:
                    await recover(last_result, errors)
                except Exception as exc:
                    errors.append(
                        f"Recovery failed: {str(exc)}"
                    )

        return {
            "success": False,
            "attempts": attempts,
            "result": last_result,
            "verified": False,
            "errors": errors,
        }
