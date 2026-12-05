"""In-memory store for resolutions and approvals.

A resolution goes live only when BOTH happen: a human confirms the approval
AND the approval.confirmed webhook arrives. Either one alone is not enough.
"""
from __future__ import annotations

import itertools

from . import audit
from .models import Approval, Resolution


class Store:
    def __init__(self) -> None:
        self.resolutions: dict[str, Resolution] = {}
        self.approvals: dict[str, Approval] = {}
        self._res_counter = itertools.count(1)
        self._appr_counter = itertools.count(1)

    def reset(self) -> None:
        self.resolutions.clear()
        self.approvals.clear()
        self._res_counter = itertools.count(1)
        self._appr_counter = itertools.count(1)

    def create_resolution(
        self,
        ticket_id: str,
        kind: str,
        draft_text: str,
        citations: list[str],
    ) -> Resolution:
        rid = f"RES-{next(self._res_counter):03d}"
        resolution = Resolution(
            id=rid,
            ticket_id=ticket_id,
            kind=kind,  # type: ignore[arg-type]
            draft_text=draft_text,
            citations=citations,
            status="pending_approval",
        )
        self.resolutions[rid] = resolution
        audit.log_event(
            "resolution_created_pending_approval",
            {"resolution_id": rid, "ticket_id": ticket_id, "kind": kind},
        )
        return resolution

    def create_approval(self, resolution_id: str, summary: str) -> Approval:
        aid = f"APR-{next(self._appr_counter):03d}"
        approval = Approval(id=aid, resolution_id=resolution_id)
        self.approvals[aid] = approval
        resolution = self.resolutions.get(resolution_id)
        if resolution is not None:
            resolution.approval_id = aid
        audit.log_event(
            "approval_requested",
            {"approval_id": aid, "resolution_id": resolution_id, "summary": summary},
        )
        return approval

    def confirm_human(self, approval_id: str) -> Approval | None:
        approval = self.approvals.get(approval_id)
        if approval is None:
            return None
        approval.human_confirmed = True
        audit.log_event("approval_human_confirmed", {"approval_id": approval_id})
        self._maybe_go_live(approval)
        return approval

    def webhook_confirmed(self, resolution_id: str) -> Approval | None:
        resolution = self.resolutions.get(resolution_id)
        if resolution is None or resolution.approval_id is None:
            return None
        approval = self.approvals.get(resolution.approval_id)
        if approval is None:
            return None
        approval.webhook_confirmed = True
        audit.log_event(
            "approval_webhook_confirmed",
            {"approval_id": approval.id, "resolution_id": resolution_id},
        )
        self._maybe_go_live(approval)
        return approval

    def reject(self, approval_id: str) -> Approval | None:
        approval = self.approvals.get(approval_id)
        if approval is None:
            return None
        approval.status = "rejected"
        resolution = self.resolutions.get(approval.resolution_id)
        if resolution is not None:
            resolution.status = "rejected"
        audit.log_event("approval_rejected", {"approval_id": approval_id})
        return approval

    def _maybe_go_live(self, approval: Approval) -> None:
        if not (approval.human_confirmed and approval.webhook_confirmed):
            return
        approval.status = "confirmed"
        resolution = self.resolutions.get(approval.resolution_id)
        if resolution is not None and resolution.status == "pending_approval":
            resolution.status = "live"
            audit.log_event(
                "resolution_live",
                {"resolution_id": resolution.id, "approval_id": approval.id},
            )
