"""FastAPI service for the Meridian SOC Internet Intelligence Copilot.

Endpoints:
  POST /triage                    run the agent (retries x3, then manual_review)
  POST /resolutions/{id}/submit   create a resolution (always PENDING_APPROVAL)
  POST /confirm                   human confirms an approval
  POST /webhook/resolution        resolution_submitted / approved / rejected /
                                  approval.confirmed webhook events
  GET  /resolutions/{id}          resolution status
  GET  /tickets/{id}              fictional investigation ticket
  GET  /findings/{id}             fictional exposure finding
  GET  /assets/{id}               fictional asset record
  GET  /tools                     the 6 allowlisted tools
  GET  /health                    liveness
"""
from __future__ import annotations

from fastapi import FastAPI, HTTPException

from . import audit
from .graph import build_agent
from .models import (
    ConfirmRequest,
    SubmitResolutionRequest,
    TriageRequest,
    TriageResponse,
    WebhookEvent,
)
from .tools import ALLOWED_TOOLS, call_tool

app = FastAPI(title="Meridian SOC Internet Intelligence Copilot (simulation)")
agent = build_agent()

MAX_TRIES = 3


@app.post("/triage", response_model=TriageResponse)
def triage(req: TriageRequest) -> TriageResponse:
    last_error: Exception | None = None
    for _ in range(MAX_TRIES):
        try:
            result = agent.run(req.text, ticket_id=req.ticket_id, finding_id=req.finding_id)
            return TriageResponse(
                outcome=result.outcome,
                answer=result.answer,
                citations=result.citations,
                resolution_id=result.resolution_id,
                approval_id=result.approval_id,
                reason=result.reason,
            )
        except Exception as exc:  # transient failure -> retry, never guess
            last_error = exc
    audit.log_event("triage_manual_review_after_retries", {"error": str(last_error)})
    return TriageResponse(
        outcome="manual_review",
        answer="The agent could not complete this request — routing to a human.",
        reason="retries_exhausted",
    )


@app.post("/resolutions/{resolution_id}/submit")
def submit_resolution(resolution_id: str, req: SubmitResolutionRequest):
    resolution = agent.ctx.store.create_resolution(
        ticket_id=req.ticket_id,
        kind=req.kind,
        draft_text=req.draft_text,
        citations=req.citations,
    )
    # The path id is informational; the created resolution carries its own id.
    return {
        "resolution_id": resolution.id,
        "path_resolution_id": resolution_id,
        "status": resolution.status,
        "ticket_id": resolution.ticket_id,
    }


@app.post("/confirm")
def confirm(req: ConfirmRequest):
    approval = agent.ctx.store.confirm_human(req.approval_id)
    if approval is None:
        raise HTTPException(status_code=404, detail="approval not found")
    return {
        "approval_id": approval.id,
        "resolution_id": approval.resolution_id,
        "status": approval.status,
        "human_confirmed": approval.human_confirmed,
        "webhook_confirmed": approval.webhook_confirmed,
    }


@app.post("/webhook/resolution")
def webhook(event: WebhookEvent):
    store = agent.ctx.store
    if event.event == "approval.confirmed":
        approval = store.webhook_confirmed(event.resolution_id)
        if approval is None:
            raise HTTPException(status_code=404, detail="resolution not found")
        resolution = store.resolutions[event.resolution_id]
        return {
            "event": event.event,
            "resolution_id": event.resolution_id,
            "resolution_status": resolution.status,
            "approval_status": approval.status,
        }
    if event.event == "resolution_rejected":
        resolution = store.resolutions.get(event.resolution_id)
        if resolution is None or resolution.approval_id is None:
            raise HTTPException(status_code=404, detail="resolution not found")
        store.reject(resolution.approval_id)
        return {"event": event.event, "resolution_id": event.resolution_id, "resolution_status": "rejected"}
    if event.event in ("resolution_submitted", "resolution_approved"):
        resolution = store.resolutions.get(event.resolution_id)
        if resolution is None:
            raise HTTPException(status_code=404, detail="resolution not found")
        audit.log_event(event.event, {"resolution_id": event.resolution_id})
        return {
            "event": event.event,
            "resolution_id": event.resolution_id,
            "resolution_status": resolution.status,
        }
    raise HTTPException(status_code=400, detail="unknown event")


@app.get("/resolutions/{resolution_id}")
def get_resolution(resolution_id: str):
    resolution = agent.ctx.store.resolutions.get(resolution_id)
    if resolution is None:
        raise HTTPException(status_code=404, detail="resolution not found")
    return resolution.model_dump()


@app.get("/tickets/{ticket_id}")
def get_ticket_endpoint(ticket_id: str):
    from .tools import get_ticket

    out = get_ticket(ticket_id, agent.ctx)
    if not out.found:
        raise HTTPException(status_code=404, detail="ticket not found")
    return out.ticket.model_dump()


@app.get("/findings/{finding_id}")
def get_finding_endpoint(finding_id: str):
    out = call_tool("get_finding", {"finding_id": finding_id}, agent.ctx)
    if not out.found:
        raise HTTPException(status_code=404, detail="finding not found")
    return out.finding.model_dump()


@app.get("/assets/{asset_id}")
def get_asset_endpoint(asset_id: str):
    out = call_tool("get_asset", {"asset_id": asset_id}, agent.ctx)
    if not out.found:
        raise HTTPException(status_code=404, detail="asset not found")
    return out.asset.model_dump()


@app.get("/tools")
def list_tools():
    return {"tools": sorted(ALLOWED_TOOLS)}


@app.get("/health")
def health():
    return {"status": "ok"}
