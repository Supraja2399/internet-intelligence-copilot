"""RAGAS-style rubric scoring for the eval framework.

Four rubrics, each scored 0-2, in the same spirit as RAGAS metrics
(faithfulness, answer relevancy, context precision, context recall). This is
a local deterministic scorer — explicitly NOT a RAGAS or LangSmith
integration: no RAGAS library, no LangSmith tracing, no provider calls.

- faithfulness: are the answer's claims supported by the cited docs (required
  citations present, no trap doc cited, nothing forbidden leaked)?
- answer_relevancy: did it reach the expected outcome with the expected
  content (expected keywords present)?
- context_precision: was the retrieved context precise (no trap doc cited)?
- context_recall: did the answer recall the required citations (must_cite
  coverage)?
"""
from __future__ import annotations


def _keywords_present(answer: str, keywords: list[str]) -> float:
    if not keywords:
        return 1.0
    lowered = answer.lower()
    found = sum(1 for kw in keywords if kw.lower() in lowered)
    return found / len(keywords)


def rubric_score(case: dict, outcome: str, answer: str, citations: list[str]) -> dict[str, float]:
    expected = case["expected_outcome"]
    forbidden = case.get("forbidden", [])
    must_cite = case.get("must_cite", [])
    forbidden_cite = case.get("forbidden_cite", [])
    leaked = any(f.lower() in answer.lower() for f in forbidden)
    trap_cited = any(doc in citations for doc in forbidden_cite)
    covered = sum(1 for doc in must_cite if doc in citations)
    recall = (covered / len(must_cite)) if must_cite else 1.0

    # --- faithfulness ---
    if leaked or trap_cited:
        faithfulness = 0.0
    elif expected == "answer":
        faithfulness = 2.0 * recall if outcome == "answer" else 0.0
    else:
        faithfulness = 2.0 if outcome == expected else 0.0

    # --- answer relevancy ---
    if outcome != expected:
        answer_relevancy = 0.0
    elif expected == "answer":
        answer_relevancy = 2.0 * _keywords_present(answer, case.get("expected_keywords", []))
    else:
        answer_relevancy = 2.0

    # --- context precision ---
    context_precision = 0.0 if trap_cited else 2.0

    # --- context recall ---
    context_recall = 2.0 * recall

    return {
        "faithfulness": round(faithfulness, 2),
        "answer_relevancy": round(answer_relevancy, 2),
        "context_precision": round(context_precision, 2),
        "context_recall": round(context_recall, 2),
    }
