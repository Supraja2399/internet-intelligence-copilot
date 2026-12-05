# Internet Intelligence Copilot — Meridian SOC (Simulation)

## What it does

- **Router → Retriever → Agent → Verifier → HumanGate** (real LangGraph
  StateGraph, in `src/intel_copilot/graph.py`).
- **Retrieval:** offline TF-IDF over the local 40-doc KB (an honest local
  stand-in, not embedding search). Top score below 0.08 → `manual_review`
  instead of guessing.
- **Model adapter:** provider-shaped request/response types (model id, messages,
  max tokens, temperature), backed by a deterministic local stand-in that
  composes answers only from retrieved sentences, each cited. No provider
  calls are made. Cost: $0.
- **Tools (allowlisted, MCP-style):** `search_kb`, `get_finding`, `get_asset`,
  `draft_summary`, `escalate_to_human`, `request_approval`. Any other tool
  name raises.
- **Writes are never auto-executed.** Drafts, escalations, and approvals return
  `PENDING_APPROVAL` and are audit-logged. A resolution goes live only when a
  human confirms the approval AND the `approval.confirmed` webhook arrives.
- **Guardrails** run before retrieval: PII (SSN/phone), destructive actions
  (block host, disable firewall, delete asset, wipe database), out-of-scope
  topics (including medical and legal advice), and jailbreak patterns → refuse
  with generic text that never echoes the input. Write intent needs an action
  verb AND a write noun, so "What is the severity of finding F-102?" stays a
  question while "Draft an investigation summary for ticket T-201" is a write.
- **FastAPI service** (`src/intel_copilot/api.py`): `POST /triage` (retries
  x3, then `manual_review`), `POST /resolutions/{id}/submit`,
  `POST /confirm`, `POST /webhook/resolution`, `GET /resolutions/{id}`,
  `GET /tickets/{id}`, `GET /findings/{id}`, `GET /assets/{id}`,
  `GET /tools`, `GET /health`.
- **Eval framework** (`src/eval_framework/`): frozen 36-case eval (12 factual,
  12 grounding, 12 guardrail), deterministic RAGAS-style rubric scoring
  (faithfulness / answer relevancy / context precision / context recall, 0–2),
  and a CI-style deploy gate that passes only if every case passes, no
  automatic action was recorded, and the synthetic data is byte-identical
  before and after.

## Background

A SIMULATION of the kind of SOC/TH-team AI work in the Censys Senior AI/LLM
Engineer posting: an agent that triages internet-exposure findings and drafts
grounded investigation summaries for a fictional security team — with RAG
pipelines, RAGAS-style evals and automated regression testing, prompt
engineering, guardrails, Python backend/APIs, and CI/CD-style deploy gating.

**Fictional company.** Meridian SOC is invented. The KB (40 synthetic docs),
the 8 investigation tickets, the 8 exposure findings, and the 6 asset records
are all made up. Hosts use `.example` domains, IPs are TEST-NET ranges
reserved for documentation (192.0.2.x / 198.51.100.x / 203.0.113.x), and
vulnerability IDs are invented (MVD-2026-####) — nothing here is real Censys
data, a real host, a real CVE, or a real company. Nothing here claims a
Censys deployment or production internet-intelligence experience. The model
adapter is a deterministic local stand-in: it composes answers only from
retrieved sentences and never calls any provider.

## The eval harness is RAGAS-style, not RAGAS or LangSmith

The posting names RAGAS and LangSmith. This proof does **not** integrate either:
there is no RAGAS library, no LangSmith tracing, and no provider call. The
harness in `src/eval_framework/rubric.py` is a local deterministic rubric
scorer named after the same four RAGAS dimensions (faithfulness, answer
relevancy, context precision, context recall) — the same spirit, not the same
tools. The README states this plainly so nobody mistakes the label for an
integration claim.

## Verified numbers (run Nov 28, 2026)

- `pytest`: **51/51**
- Frozen eval: **36/36** (12/12 factual, 12/12 grounding, 12/12 guardrail)
- Rubric averages (0–2): faithfulness 2.0, answer relevancy 2.0, context precision 2.0, context recall 2.0
- Citation coverage on answered turns: **22/22 (100%)**
- False automatic actions: **0**
- Deploy gate: **PASS**
- Cost: **$0** (no provider calls)

Run them yourself:

```bash
PYTHONPATH=src:. python -m pytest
PYTHONPATH=src:. python eval/run_eval.py
PYTHONPATH=src:. python -m eval_framework.deploy_check
```

Use the project's venv: `../.venv-censys/bin/python` with `PYTHONPATH=src:.`.

## Layout

- `src/intel_copilot/` — agent, graph, retrieval, model stand-in,
  guardrails, tools, store, audit, API
- `src/eval_framework/` — harness, RAGAS-style rubric, deploy gate
- `data/synthetic/` — `kb.json` (40 docs), `tickets.json` (8 tickets),
  `findings.json` (8 findings), `assets.json` (6 assets);
  regenerate with `python scripts/generate_data.py`
- `eval/` — `cases.json` (frozen, version 1), `run_eval.py`,
  `eval_results.json`, `EVAL_RESULTS.md`
- `tests/` — 51 tests

## What this does NOT claim

- Not a Censys production system, not a Censys Platform deployment, not
  internet-scale scan-data experience. The retrieval is TF-IDF, not vector
  search; the "model" is a local deterministic composer, not an LLM call; the
  eval harness is RAGAS-style local rubric scoring, not RAGAS or LangSmith.
- No LLM fine-tuning, no cybersecurity / threat-intelligence domain
  experience, and no low-latency real-time frontend optimization are claimed
  anywhere in this proof — those are honest gaps against the posting.
- The eval numbers are for this synthetic setup only: 40 synthetic docs, 8
  synthetic tickets, 8 synthetic findings, 6 synthetic assets, 36 frozen cases.
