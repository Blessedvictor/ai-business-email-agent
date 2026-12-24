from datetime import datetime, timezone
from typing import Any
import uuid


class ApprovalEngine:

    def __init__(self):
        self.pending_approvals = {}

    def requires_approval(self, action: str) -> bool:
        sensitive_actions = {
            "send_email",
            "delete_email",
            "forward_email",
            "update_customer_record",
        }

        return action in sensitive_actions

    def request_approval(
        self,
        action: str,
        arguments: dict[str, Any],
    ) -> dict[str, Any]:

        approval_id = str(uuid.uuid4())

        request = {
            "approval_id": approval_id,
            "action": action,
            "arguments": arguments,
            "status": "pending",
            "created_at": datetime.now(
                timezone.utc
            ).isoformat(),
        }

        self.pending_approvals[approval_id] = request

        return request

    def decide(
        self,
        approval_id: str,
        decision: str,
    ) -> dict[str, Any]:

        if decision not in {"approved", "rejected"}:
            raise ValueError("Invalid approval decision.")

        request = self.pending_approvals.get(approval_id)

        if request is None:
            raise ValueError("Approval request not found.")

        if request["status"] != "pending":
            raise ValueError("Request already decided.")

        request["status"] = decision

        request["decided_at"] = datetime.now(
            timezone.utc
        ).isoformat()

        return request

    def get_pending(self) -> list[dict[str, Any]]:
        return [
            request
            for request in self.pending_approvals.values()
            if request["status"] == "pending"
        ]
