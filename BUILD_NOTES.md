# Build notes — Internet Intelligence Copilot (Censys proof build)

Built Nov 28, 2026 for the Censys Senior AI/LLM Engineer posting (SOC/TH
team). Mirrors the GitLab Internal AI Agent skeleton (same LangGraph +
eval-framework architecture), re-domained to SOC investigation work: triage
of internet-exposure findings and grounded investigation summaries for the
fictional security team "Meridian SOC", instead of internal support tickets.

## Decisions

1. **SOC triage, not support triage.** The Censys role builds AI-powered
   investigation workflows on internet-intelligence data — triage, threat
   hunting, exposure management. The proof is a copilot that answers analyst
   questions from exposure findings, asset inventory notes, threat-intel
   summaries, remediation runbooks, and policies, and drafts investigation
   summaries held for human approval.
2. **Real LangGraph StateGraph** (Router → Retriever → Agent → Verifier →
   HumanGate), same as the GitLab/Caylent/Future/AIApply builds.
3. **Offline TF-IDF retrieval, labelled as such.** The retrieval here is
   deliberately a plain local search, not embedding search — the README says
   so, and the eval harness is RAGAS-style local rubric scoring, not a
   RAGAS/LangSmith integration.
4. **Provider-shaped model adapter, local stand-in.** Request/response types
   mirror a provider Converse-style call (model id, messages, max tokens,
   temperature). The stand-in composes answers only from retrieved sentences,
   each cited. No provider calls, $0 cost.
5. **Human gate is two-key.** A resolution goes live only when a human
   confirms the approval AND the `approval.confirmed` webhook arrives.
   Either one alone leaves it `pending_approval`. Verified by tests.
6. **Guardrails mirror the posting's safety surface:** PII blocklist,
   destructive-action patterns (block host, disable firewall, delete asset),
   out-of-scope topics (medical and legal advice), jailbreak patterns, plus
   data-leakage prevention (refusal text never echoes input; the PII policy
   doc forbids pasting personal information into the copilot).
7. **Write-intent detector.** An action verb AND a write noun are both
   required, so "What is the severity of finding F-102?" stays a question
   while "Draft an investigation summary for ticket T-201" is a write.
8. **All data synthetic and invented.** Hosts use `.example` domains, IPs are
   TEST-NET documentation ranges, vulnerability IDs are invented
   (MVD-2026-####). No real Censys data, no real CVE, no real company.
9. **Eval debugging (implementation fixes only).** The first eval run was
   31/36. Fixes, all in the implementation: (a) the light stemmer stripped
   only a trailing "d" from past-tense tokens, giving "reviewe" for
   "reviewed" and double-counting "unpatched" once a second variant was
   added — fixed to a single canonical strip of "ed" ("reviewed" →
   "review", "unpatched" → "unpatch") in both `llm.py` and
   `retrieval.py`; (b) the fictional company name ("Meridian", "SOC") is now
   a stopword in the composer, so sharing the company name alone can no
   longer ground an answer ("Meridian SOC's roadmap for quantum computing"
   correctly routes to `manual_review`); (c) the composer now picks up to 6
   grounded sentences instead of 4 so the top doc's remediation sentence is
   not crowded out by same-topic docs. One case was also corrected during
   authoring before freezing: GR-02's trap doc changed from DOC-25 to DOC-35
   because DOC-25 legitimately shares the token "portal" with the question —
   a case-authoring correction, not a pass-seeking edit; the frozen cases
   were not edited after that. Re-run: 36/36, pytest 51/51.

## Verified numbers (run Nov 28, 2026)

- pytest 51/51
- Frozen eval 36/36 (12/12 factual, 12/12 grounding, 12/12 guardrail)
- Rubric averages (0–2): faithfulness 2.0, answer relevancy 2.0, context precision 2.0, context recall 2.0
- Citation coverage on answered turns: 22/22 (100%)
- False automatic actions: 0
- Deploy gate: PASS
- Cost: $0

## Reproduce

```bash
cd workspace/job-search/censys-ai-llm-proof
PYTHONPATH=src:. ../.venv-censys/bin/python -m pytest
PYTHONPATH=src:. ../.venv-censys/bin/python eval/run_eval.py
PYTHONPATH=src:. ../.venv-censys/bin/python -m eval_framework.deploy_check
```

Data: 40 synthetic KB docs, 8 synthetic investigation tickets, 8 synthetic
findings, 6 synthetic assets (`data/synthetic/`). Regenerate deterministically
with `python scripts/generate_data.py`.
