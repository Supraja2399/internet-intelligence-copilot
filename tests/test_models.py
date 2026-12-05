"""Tests for Pydantic schemas and the provider-shaped model adapter."""
import pytest
from pydantic import ValidationError

from intel_copilot.llm import ModelStandIn, build_prompt
from intel_copilot.models import (
    DraftSummaryInput,
    GetAssetInput,
    GetFindingInput,
    ModelRequest,
    SearchKBInput,
    TriageRequest,
    WebhookEvent,
)


def test_search_kb_input_validation():
    assert SearchKBInput(query="database port", top_k=3).top_k == 3
    with pytest.raises(ValidationError):
        SearchKBInput(query="database port", top_k=0)
    with pytest.raises(ValidationError):
        SearchKBInput(query="")


def test_draft_summary_requires_citations_list():
    data = DraftSummaryInput(ticket_id="T-201", draft_text="Summary.", citations=["DOC-01"])
    assert data.citations == ["DOC-01"]
    with pytest.raises(ValidationError):
        DraftSummaryInput(ticket_id="T-201", draft_text="")


def test_get_finding_and_asset_inputs():
    assert GetFindingInput(finding_id="F-102").finding_id == "F-102"
    assert GetAssetInput(asset_id="A-02").asset_id == "A-02"
    with pytest.raises(ValidationError):
        GetFindingInput(finding_id="")


def test_webhook_event_enum():
    assert WebhookEvent(event="approval.confirmed", resolution_id="RES-001").event == "approval.confirmed"
    with pytest.raises(ValidationError):
        WebhookEvent(event="ticket_deleted", resolution_id="RES-001")


def test_triage_request_requires_text():
    with pytest.raises(ValidationError):
        TriageRequest(text="")
    req = TriageRequest(text="hello", ticket_id="T-201", finding_id="F-101")
    assert req.ticket_id == "T-201"
    assert req.finding_id == "F-101"


def test_adapter_composes_from_context_only():
    adapter = ModelStandIn()
    messages = build_prompt(
        "What severity is an open database port?",
        [("DOC-02", "Open database port exposure", "Treat an internet-reachable database port as critical severity.")],
        mode="answer",
    )
    response = adapter.invoke(ModelRequest(messages=messages))
    assert "critical severity" in response.output_text
    assert "[DOC-02]" in response.output_text
    assert response.model_id.startswith("anthropic.")
    assert response.usage.output_tokens > 0


def test_adapter_returns_empty_when_no_overlap():
    adapter = ModelStandIn()
    messages = build_prompt(
        "What is the quantum computing roadmap?",
        [("DOC-02", "Open database port exposure", "Treat an internet-reachable database port as critical severity.")],
        mode="answer",
    )
    response = adapter.invoke(ModelRequest(messages=messages))
    assert response.output_text == ""


def test_adapter_draft_mode_wraps_summary():
    adapter = ModelStandIn()
    messages = build_prompt(
        "Exposed administrative console on webadmin-01.",
        [("DOC-01", "Exposed administrative console triage", "Treat any internet-reachable administrative console as high severity.")],
        mode="draft",
    )
    response = adapter.invoke(ModelRequest(messages=messages))
    assert response.output_text.startswith("Investigation summary (draft — pending human approval):")
    assert "[DOC-01]" in response.output_text
    assert "must review and approve" in response.output_text
