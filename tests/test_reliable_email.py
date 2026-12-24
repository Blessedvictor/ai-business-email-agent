import asyncio

from app.agent.reliable_email import ReliableEmailActions


# Temporary simulated email database
email_database = {}


async def send_email(email_data):
    email_id = len(email_database) + 1

    email = {
        "id": email_id,
        "sender": email_data["sender"],
        "recipient": email_data["recipient"],
        "subject": email_data["subject"],
        "body": email_data["body"],
        "status": "sent",
    }

    email_database[email_id] = email

    return {"id": email_id, "status": "sent"}


async def get_email(email_id):
    return email_database.get(email_id)


async def main():

    agent = ReliableEmailActions(
        send_email=send_email,
        get_email=get_email,
    )

    email_data = {
        "sender": "business@example.com",
        "recipient": "customer@example.com",
        "subject": "Order Confirmation",
        "body": "Your order has been received.",
    }

    result = await agent.send_and_verify(email_data)

    print("\nAGENT EXECUTION RESULT")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
