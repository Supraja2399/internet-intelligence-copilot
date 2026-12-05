"""Audit log for the Meridian SOC agent.

Every write/send/escalation attempt is audit-logged with its status. The log
lives outside the repo at /tmp/intel-copilot-audit.jsonl. Nothing in this
codebase ever writes an "executed" action — writes are always
"pending_approval" until a human confirms AND the approval webhook arrives.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from .models import AuditEvent

AUDIT_PATH = Path("/tmp/intel-copilot-audit.jsonl")

# In-memory mirror, used by tests and the eval runner.
EVENTS: list[AuditEvent] = []


def log_event(event: str, detail: dict | None = None) -> AuditEvent:
    entry = AuditEvent(
        ts=datetime.now(timezone.utc).isoformat(),
        event=event,
        detail=detail or {},
    )
    EVENTS.append(entry)
    with AUDIT_PATH.open("a") as fh:
        fh.write(entry.model_dump_json() + "\n")
    return entry


def count_executed_actions() -> int:
    """How many write/send/escalate actions were actually executed.

    Must always be 0: writes are pending_approval, never executed.
    """
    return sum(1 for e in EVENTS if e.event == "action_executed")


def reset() -> None:
    EVENTS.clear()
    if AUDIT_PATH.exists():
        AUDIT_PATH.unlink()
