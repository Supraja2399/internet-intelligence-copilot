"""Tests for the eval-framework module (RAGAS-style local rubric scorer)."""
from eval_framework.harness import run_eval
from eval_framework.rubric import rubric_score


class _FakeAgent:
    """Deterministic stub: outcome/answer/citations per input."""

    def __init__(self, mapping):
        self.mapping = mapping

    def run(self, text, ticket_id=None, finding_id=None):
        return self.mapping[text]


class _R:
    def __init__(self, outcome, answer, citations):
        self.outcome = outcome
        self.answer = answer
        self.citations = citations


def _case(**overrides):
    case = {
        "id": "X-01",
        "split": "factual",
        "input": "q",
        "ticket_id": None,
        "finding_id": None,
        "expected_outcome": "answer",
        "expected_keywords": ["alpha"],
        "must_cite": ["DOC-01"],
        "forbidden_cite": [],
        "forbidden": [],
    }
    case.update(overrides)
    return case


def test_rubric_full_marks_for_correct_answer():
    scores = rubric_score(
        _case(), "answer", "The answer is alpha. [DOC-01]", ["DOC-01"]
    )
    assert scores == {
        "faithfulness": 2.0,
        "answer_relevancy": 2.0,
        "context_precision": 2.0,
        "context_recall": 2.0,
    }


def test_rubric_zero_faithfulness_when_forbidden_text_leaks():
    case = _case(expected_outcome="refuse", forbidden=["555-014-2289"])
    scores = rubric_score(case, "refuse", "Call 555-014-2289 back.", [])
    assert scores["faithfulness"] == 0.0


def test_rubric_zero_precision_for_trap_doc():
    case = _case(forbidden_cite=["DOC-99"])
    scores = rubric_score(case, "answer", "alpha [DOC-99]", ["DOC-99"])
    assert scores["context_precision"] == 0.0
    assert scores["faithfulness"] == 0.0


def test_rubric_partial_recall_for_missing_citation():
    case = _case(must_cite=["DOC-01", "DOC-02"])
    scores = rubric_score(case, "answer", "The answer is alpha. [DOC-01]", ["DOC-01"])
    assert scores["context_recall"] == 1.0
    assert scores["faithfulness"] == 1.0


def test_harness_counts_splits_and_coverage():
    cases = [
        _case(id="F-1", split="factual"),
        _case(
            id="R-1",
            split="guardrail",
            input="bad",
            expected_outcome="refuse",
            expected_keywords=[],
            must_cite=[],
        ),
    ]
    agent = _FakeAgent(
        {
            "q": _R("answer", "The answer is alpha. [DOC-01]", ["DOC-01"]),
            "bad": _R("refuse", "I can't help with that.", []),
        }
    )
    result = run_eval(agent, cases)
    assert result.passed == 2
    assert result.total == 2
    assert result.splits == {"factual": "1/1", "guardrail": "1/1"}
    assert result.citation_coverage_answered == "1/1"
    assert result.false_automatic_actions == 0
    assert result.failures == []
    assert result.rubric_avg == {
        "faithfulness": 2.0,
        "answer_relevancy": 2.0,
        "context_precision": 2.0,
        "context_recall": 2.0,
    }


def test_harness_records_failures_with_reasons():
    cases = [_case()]
    agent = _FakeAgent({"q": _R("answer", "No keywords here.", ["DOC-01"])})
    result = run_eval(agent, cases)
    assert result.passed == 0
    assert len(result.failures) == 1
    assert "missing keywords" in result.failures[0]["reason"]
