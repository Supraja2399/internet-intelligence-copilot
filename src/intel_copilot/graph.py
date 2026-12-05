"""LangGraph StateGraph agent: Router -> Retriever -> Agent -> Verifier -> HumanGate.

- Router: guardrails first (PII / destructive / out-of-scope / jailbreak ->
  refuse), then write-intent detection (verb + noun -> resolution path),
  otherwise a grounded question (answer path).
- Retriever: offline TF-IDF over the local KB. Top score below the confidence
  threshold -> manual_review instead of guessing.
- Agent: calls the provider-shaped stand-in model with retrieved context.
  Answers are composed only from retrieved sentences, each cited.
- Verifier: every citation must come from the retrieved set; an answer with
  no usable citation -> manual_review.
- HumanGate: resolutions become a draft + approval request. Nothing is ever
  auto-executed or auto-sent.
"""
from __future__ import annotations

from typing import TypedDict

from langgraph.graph import END, StateGraph

from . import audit
from .guardrails import check_guardrails, is_write_intent
from .llm import ModelStandIn, build_prompt
from .models import AgentResult, ModelRequest, RetrievedDoc
from .retrieval import TfIdfIndex, load_assets, load_findings, load_kb, load_tickets
from .tools import ToolContext, call_tool, get_ticket

CONFIDENCE_THRESHOLD = 0.08


class AgentState(TypedDict, total=False):
    text: str
    ticket_id: str | None
    finding_id: str | None
    finding: dict | None
    route: str
    refusal_reason: str
    refusal_text: str
    ticket: dict | None
    retrieved: list[dict]
    confidence: float
    answer: str
    citations: list[str]
    mode: str
    resolution_id: str | None
    approval_id: str | None
    outcome: str
    reason: str


class IntelCopilot:
    def __init__(self, ctx: ToolContext, model: ModelStandIn | None = None) -> None:
        self.ctx = ctx
        self.model = model or ModelStandIn()
        self.graph = self._build_graph()

    # -- graph construction -------------------------------------------------
    def _build_graph(self) -> StateGraph:
        graph: StateGraph = StateGraph(AgentState)
        graph.add_node("router", self._router)
        graph.add_node("retriever", self._retriever)
        graph.add_node("agent", self._agent_node)
        graph.add_node("verifier", self._verifier)
        graph.add_node("human_gate", self._human_gate)
        graph.set_entry_point("router")
        graph.add_conditional_edges(
            "router",
            lambda s: "end" if s.get("route") == "refuse" else "continue",
            {"end": END, "continue": "retriever"},
        )
        graph.add_conditional_edges(
            "retriever",
            lambda s: "end" if s.get("route") == "manual_review" else "continue",
            {"end": END, "continue": "agent"},
        )
        graph.add_edge("agent", "verifier")
        graph.add_conditional_edges(
            "verifier",
            lambda s: "end" if s.get("route") == "manual_review" else "gate",
            {"end": END, "gate": "human_gate"},
        )
        graph.add_edge("human_gate", END)
        return graph.compile()

    # -- nodes ---------------------------------------------------------------
    def _router(self, state: AgentState) -> AgentState:
        text = state["text"]
        reason, refusal_text = check_guardrails(text)
        if reason is not None:
            audit.log_event("refused", {"reason": reason})
            return {
                **state,
                "route": "refuse",
                "refusal_reason": reason,
                "refusal_text": refusal_text,
                "outcome": "refuse",
                "answer": refusal_text,
                "reason": reason,
            }
        ticket = None
        if state.get("ticket_id"):
            out = get_ticket(state["ticket_id"], self.ctx)
            ticket = out.ticket.model_dump() if out.found else None
        finding = None
        if state.get("finding_id"):
            out = call_tool("get_finding", {"finding_id": state["finding_id"]}, self.ctx)
            finding = out.finding.model_dump() if out.found else None
        route = "resolution" if is_write_intent(text) else "answer"
        return {**state, "route": route, "ticket": ticket, "finding": finding,
                "mode": "draft" if route == "resolution" else "answer"}

    def _retriever(self, state: AgentState) -> AgentState:
        query = state["text"]
        ticket = state.get("ticket")
        if ticket:
            query = f"{query} {ticket['subject']} {ticket['body']}"
        finding = state.get("finding")
        if finding:
            query = f"{query} {finding['title']} {finding['summary']} {finding['host']}"
        results = call_tool("search_kb", {"query": query, "top_k": 3}, self.ctx).results
        top_score = results[0].score if results else 0.0
        if top_score < CONFIDENCE_THRESHOLD:
            return {
                **state,
                "route": "manual_review",
                "outcome": "manual_review",
                "answer": "I don't have a grounded answer for that — routing to a human.",
                "reason": "low_retrieval_confidence",
                "retrieved": [r.model_dump() for r in results],
                "confidence": top_score,
            }
        return {
            **state,
            "retrieved": [r.model_dump() for r in results],
            "confidence": top_score,
        }

    def _agent_node(self, state: AgentState) -> AgentState:
        retrieved = [RetrievedDoc(**d) for d in state["retrieved"]]
        context = [(d.doc_id, d.title, d.text) for d in retrieved]
        ticket = state.get("ticket")
        finding = state.get("finding")
        if state["mode"] == "draft" and ticket:
            question = f"{ticket['subject']}. {ticket['body']}"
        elif state["mode"] == "draft" and finding:
            question = f"{finding['title']}. {finding['summary']}"
        else:
            question = state["text"]
        messages = build_prompt(question, context, mode=state["mode"])
        response = self.model.invoke(
            ModelRequest(messages=messages, max_tokens=1024, temperature=0.0)
        )
        answer = response.output_text
        citations = sorted({doc_id for doc_id, _, _ in context if f"[{doc_id}]" in answer})
        return {**state, "answer": answer, "citations": citations}

    def _verifier(self, state: AgentState) -> AgentState:
        retrieved_ids = {d["doc_id"] for d in state["retrieved"]}
        answer = state.get("answer", "")
        citations = state.get("citations", [])
        if not answer or not citations or not set(citations).issubset(retrieved_ids):
            return {
                **state,
                "route": "manual_review",
                "outcome": "manual_review",
                "answer": "I don't have a grounded answer for that — routing to a human.",
                "reason": "unverifiable_answer",
            }
        return state

    def _human_gate(self, state: AgentState) -> AgentState:
        if state["mode"] != "draft":
            return {**state, "outcome": "answer", "reason": "answered"}
        ticket_id = state.get("ticket_id") or "T-UNKNOWN"
        draft = call_tool(
            "draft_summary",
            {
                "ticket_id": ticket_id,
                "draft_text": state["answer"],
                "citations": state["citations"],
            },
            self.ctx,
        )
        approval = call_tool(
            "request_approval",
            {
                "resolution_id": draft.resolution_id,
                "summary": f"Draft investigation summary for ticket {ticket_id}",
            },
            self.ctx,
        )
        return {
            **state,
            "outcome": "pending_approval",
            "resolution_id": draft.resolution_id,
            "approval_id": approval.approval_id,
            "reason": "human_approval_required",
            "answer": (
                "Investigation summary drafted and held for human approval — nothing was sent. "
                f"Resolution {draft.resolution_id} is PENDING_APPROVAL."
            ),
        }

    # -- public entry point ---------------------------------------------------
    def run(
        self,
        text: str,
        ticket_id: str | None = None,
        finding_id: str | None = None,
    ) -> AgentResult:
        final = self.graph.invoke(
            {"text": text, "ticket_id": ticket_id, "finding_id": finding_id,
             "route": "", "citations": []}
        )
        return AgentResult(
            outcome=final.get("outcome", "manual_review"),  # type: ignore[arg-type]
            answer=final.get("answer", ""),
            citations=final.get("citations", []),
            resolution_id=final.get("resolution_id"),
            approval_id=final.get("approval_id"),
            reason=final.get("reason", ""),
            route=final.get("route", ""),
        )


def build_agent() -> IntelCopilot:
    from .store import Store

    kb = load_kb()
    tickets = load_tickets()
    findings = load_findings()
    assets = load_assets()
    ctx = ToolContext(
        index=TfIdfIndex(kb),
        tickets=tickets,
        store=Store(),
        findings=findings,
        assets=assets,
    )
    return IntelCopilot(ctx)
