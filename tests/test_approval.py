from app.agent.approval import ApprovalEngine


approval = ApprovalEngine()

# Check whether approval is necessary
action = "send_email"

print("Requires approval:")
print(approval.requires_approval(action))

# Request approval
request = approval.request_approval(
    action="send_email",
    arguments={
        "recipient": "customer@example.com",
        "subject": "Order Update",
        "body": "Your order has been processed."
    }
)

print("\nAPPROVAL REQUEST:")
print(request)

# Approve the request
result = approval.decide(
    approval_id=request["approval_id"],
    decision="approved"
)

print("\nAPPROVAL RESULT:")
print(result)

print("\nPENDING REQUESTS:")
print(approval.get_pending())
