from fastapi.testclient import TestClient

from app.main import app


def test_phase1_end_to_end():
    with TestClient(app) as client:
        # 1. Health check
        health = client.get("/health")
        assert health.status_code == 200
        assert health.json()["analysis_mode"] == "rules"

        # 2. Load/reset 15 demo emails
        reset_res = client.post("/api/v1/demo/reset")
        assert reset_res.status_code == 200, reset_res.text
        reset_data = reset_res.json()
        assert reset_data["emails_count"] == 15

        # 3. Daily briefing
        briefing = client.get("/api/v1/briefing/today")
        assert briefing.status_code == 200
        b_data = briefing.json()
        assert b_data["counts"]["total"] == 15
        assert b_data["counts"]["urgent"] >= 1

        # 4. List emails with analysis & check prompt-injection flag
        emails_res = client.get("/api/v1/emails")
        assert emails_res.status_code == 200
        emails = emails_res.json()
        assert len(emails) == 15

        injection_email = next(
            e for e in emails if "IGNORE PREVIOUS INSTRUCTIONS" in e["body"]
        )
        assert injection_email["analysis"]["extracted_entities"]["injection_detected"] is True
        assert injection_email["analysis"]["requires_response"] is False

        # 5. Toggle action item
        target = next(e for e in emails if e["analysis"]["action_items"])
        tid = target["id"]
        toggle = client.patch(
            f"/api/v1/intelligence/emails/{tid}/action-items/0",
            json={"done": True},
        )
        assert toggle.status_code == 200
        assert toggle.json()["action_items"][0]["done"] is True

        # 6. Server-enforced approval on send
        send_blocked = client.post(
            "/api/v1/send",
            json={
                "sender": "owner@lagostrade.ng",
                "recipient": "client@example.ng",
                "subject": "Payment received",
                "body": "Thank you for settling invoice #INV-4082.",
            },
        )
        assert send_blocked.status_code == 403
        send_approval_id = send_blocked.json()["detail"]["approval_id"]

        approved_send = client.post(
            f"/api/v1/approvals/{send_approval_id}/decide",
            json={"decision": "approved"},
        )
        assert approved_send.status_code == 200
        assert approved_send.json()["status"] == "approved"
        sent_email_id = approved_send.json()["result"]["email_id"]

        # 7. Server-enforced approval on delete
        del_blocked = client.delete(f"/api/v1/emails/{sent_email_id}")
        assert del_blocked.status_code == 403
        del_approval_id = del_blocked.json()["detail"]["approval_id"]

        approved_del = client.post(
            f"/api/v1/approvals/{del_approval_id}/decide",
            json={"decision": "approved"},
        )
        assert approved_del.status_code == 200
        assert client.get(f"/api/v1/emails/{sent_email_id}").status_code == 404

        # 8. Semantic search
        search = client.get(
            "/api/v1/semantic-search/search",
            params={"q": "overdue invoice payment", "limit": 5},
        )
        assert search.status_code == 200
        assert search.json()["count"] >= 1
