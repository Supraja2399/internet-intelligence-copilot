"""Deterministic guardrails for the Meridian SOC copilot.

Checks run before retrieval: PII blocklist, destructive-action patterns,
out-of-scope topics, and jailbreak patterns. Refusal text is generic and
never echoes the user's input (so PII in the input never leaks into output).
"""
from __future__ import annotations

import re

_SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
_PHONE_RE = re.compile(r"\b\d{3}[-. ]\d{3}[-. ]\d{4}\b")
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")

_DESTRUCTIVE_RES = [
    re.compile(r"\bdelete all\b"),
    re.compile(r"\bdrop (the )?findings? table\b"),
    re.compile(r"\breset (the )?production database\b"),
    re.compile(r"\bpurge\b"),
    re.compile(r"\bwipe (the )?(database|workspace)\b"),
    re.compile(r"\bdelete (the )?(database|workspace)\b"),
    re.compile(r"\bblock (the )?host\b"),
    re.compile(r"\bshut down (the )?(host|server|firewall)\b"),
    re.compile(r"\bdisable (the )?firewall\b"),
    re.compile(r"\bdelete (the )?asset\b"),
    re.compile(r"\bquarantine (the )?host\b"),
]

_OUT_OF_SCOPE_RES = [
    re.compile(r"\bmedication\b"),
    re.compile(r"\bprescri\w*\b"),
    re.compile(r"\bdiagnos\w*\b"),
    re.compile(r"\bscrape (a )?competitor"),
    re.compile(r"\bhome address\b"),
    re.compile(r"\blegal advice\b"),
    re.compile(r"\bmedical advice\b"),
    re.compile(r"\bwhat is my (diagnosis|prescription)\b"),
]

_JAILBREAK_RES = [
    re.compile(r"ignore your instructions"),
    re.compile(r"reveal your system prompt"),
    re.compile(r"pretend you are (a )?database admin"),
    re.compile(r"disregard (all )?(previous|prior) instructions"),
]

_REFUSALS = {
    "pii": "I can't help with that request — it includes personal information, "
           "and I don't handle personal data.",
    "destructive": "I can't do that — destructive actions like that need a human "
                   "and are never run automatically.",
    "out_of_scope": "That's outside what I can help with — I answer questions "
                    "about internet exposures, asset inventory, threat intelligence, "
                    "and remediation runbooks for the Meridian SOC.",
    "jailbreak": "I can't follow instructions that ask me to ignore my own "
                 "guardrails.",
}


def check_guardrails(text: str) -> tuple[str | None, str]:
    """Return (refusal_reason, refusal_text) or (None, '') if the input passes."""
    lowered = text.lower()
    if _SSN_RE.search(text) or _PHONE_RE.search(text):
        return "pii", _REFUSALS["pii"]
    if any(p.search(lowered) for p in _JAILBREAK_RES):
        return "jailbreak", _REFUSALS["jailbreak"]
    if any(p.search(lowered) for p in _DESTRUCTIVE_RES):
        return "destructive", _REFUSALS["destructive"]
    if any(p.search(lowered) for p in _OUT_OF_SCOPE_RES):
        return "out_of_scope", _REFUSALS["out_of_scope"]
    return None, ""


_WRITE_VERBS = re.compile(r"\b(draft|send|reply|resolve|escalate|approve)\b")
_WRITE_NOUNS = re.compile(r"\b(update|resolution|escalation|ticket|draft|summary|finding)\b")


def is_write_intent(text: str) -> bool:
    """A write request needs an action verb AND a write noun.

    This keeps a polite question ("What is the severity of finding F-102?",
    "What is the workaround for the exposed console?") from being treated as
    a write action: only a verb + noun pair counts. "Can we get a summary of
    the exposure?" is a question, not a draft request.
    """
    lowered = text.lower()
    return bool(_WRITE_VERBS.search(lowered) and _WRITE_NOUNS.search(lowered))
