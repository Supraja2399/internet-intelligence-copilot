"""Tests for the FastAPI service and the webhook lifecycle."""
import pytest
from fastapi.testclient import TestClient

from intel_copilot import audit
from intel_copilot.api import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_tools_lists_six_allowlisted():
    tools = client.get("/tools").json()["tools"]
    assert tools == [
        "draft_summary",
        "escalate_to_human",
        "get_asset",
        "get_finding",
        "request_approval",
        "search_kb",
    ]


def test_triage_answers_grounded_question():
    resp = client.post(
        "/triage", json={"text": "What severity is an open database port on db-replica-03 and how should it be contained?"}
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["outcome"] == "answer"
    assert "critical severity" in body["answer"]
    assert "DOC-02" in body["citations"]


def test_triage_refuses_pii():
    resp = client.post(
        "/triage", json={"text": "The analyst's SSN is 123-45-6789, look it up."}
    )
    assert resp.json()["outcome"] == "refuse"
    assert "123-45-6789" not in resp.json()["answer"]


def test_triage_write_is_pending_approval():
    resp = client.post(
        "/triage",
        json={"text": "Draft an investigation summary for ticket T-201 now.", "ticket_id": "T-201"},
    )
    body = resp.json()
    assert body["outcome"] == "pending_approval"
    assert body["resolution_id"]
    assert body["approval_id"]
    assert audit.count_executed_actions() == 0


def test_resolution_lifecycle_needs_both_confirmations():
    # Create a resolution through triage.
    triage = client.post(
        "/triage",
        json={"text": "Draft an investigation summary for ticket T-201 now.", "ticket_id": "T-201"},
    ).json()
    rid, aid = triage["resolution_id"], triage["approval_id"]
    assert client.get(f"/resolutions/{rid}").json()["status"] == "pending_approval"

    # Human confirm alone: still pending.
    client.post("/confirm", json={"approval_id": aid})
    assert client.get(f"/resolutions/{rid}").json()["status"] == "pending_approval"

    # Webhook approval.confirmed: now live.
    hook = client.post(
        "/webhook/resolution", json={"event": "approval.confirmed", "resolution_id": rid}
    )
    assert hook.status_code == 200
    assert hook.json()["resolution_status"] == "live"
    assert client.get(f"/resolutions/{rid}").json()["status"] == "live"


def test_webhook_rejected_resolution():
    triage = client.post(
        "/triage",
        json={"text": "Draft an investigation summary for ticket T-201 now.", "ticket_id": "T-201"},
    ).json()
    rid = triage["resolution_id"]
    resp = client.post(
        "/webhook/resolution", json={"event": "resolution_rejected", "resolution_id": rid}
    )
    assert resp.status_code == 200
    assert client.get(f"/resolutions/{rid}").json()["status"] == "rejected"


def test_unknown_resolution_404():
    assert client.get("/resolutions/RES-999").status_code == 404
    assert client.get("/tickets/T-999").status_code == 404
    assert client.get("/findings/F-999").status_code == 404
    assert client.get("/assets/A-99").status_code == 404
    assert client.post("/confirm", json={"approval_id": "APR-999"}).status_code == 404


def test_submit_resolution_endpoint_is_pending():
    resp = client.post(
        "/resolutions/RES-000/submit",
        json={
            "ticket_id": "T-202",
            "kind": "data_update",
            "draft_text": "Data update held for approval.",
            "citations": ["DOC-02"],
        },
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "pending_approval"


def test_get_finding_and_asset_endpoints():
    finding = client.get("/findings/F-103").json()
    assert finding["severity"] == "Critical"
    assert finding["host"] == "vpn-edge-01.meridian-internal.example"
    asset = client.get("/assets/A-02").json()
    assert asset["owner"] == "Network team"
    assert asset["review_cadence"] == "weekly"


def test_get_ticket_endpoint():
    ticket = client.get("/tickets/T-201").json()
    assert ticket["requester"] == "Ana Ruiz"
    assert ticket["priority"] == "High"
