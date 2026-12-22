"""Synthetic example of business-definition retrieval and guarded report execution."""

import re
from dataclasses import dataclass
from typing import Callable, Literal, Mapping, Sequence

Confidence = Literal["high", "medium", "low"]
Source = Literal["rules", "llm"]
Arguments = Mapping[str, object]
Classifier = Callable[[str], "Plan | None"]
ReportCall = Callable[[str, Arguments], object]
KnowledgeGenerator = Callable[[str, Sequence["KnowledgeDocument"]], str]

READ_ONLY_REPORTS = {
    "collections": "read_collections",
    "rentals": "read_rentals",
}

BUSINESS_DEFINITIONS = {
    "collections": "Collections are payments received and applied to invoices in a selected period.",
    "rentals": "Active rentals are equipment agreements that are currently in progress.",
}

@dataclass(frozen=True)
class Plan:
    capability: str
    confidence: Confidence
    arguments: Arguments
    source: Source


@dataclass(frozen=True)
class KnowledgeDocument:
    document_id: str
    title: str
    text: str
    terms: frozenset[str]


KNOWLEDGE_BASE = (
    KnowledgeDocument(
        "definition-collections",
        "Collections definition",
        "Collections are payments received and applied to invoices in a selected period.",
        frozenset({"collection", "collections", "payment", "payments", "invoice", "invoices", "period"}),
    ),
    KnowledgeDocument(
        "guide-new-rental",
        "New rental workflow",
        "For a new rental, onboard the client, prepare a quotation, record the client's purchase order, "
        "create a delivery or handover note, issue the invoice, record payments, and track the equipment return.",
        frozenset({"new", "rental", "client", "onboard", "quotation", "purchase", "order", "delivery",
                   "handover", "invoice", "payment", "equipment", "return", "workflow", "staff", "erp"}),
    ),
)


def retrieve_knowledge(question: str, limit: int = 2) -> tuple[KnowledgeDocument, ...]:
    """Retrieve relevant synthetic glossary or ERP onboarding notes by token overlap."""
    query_terms = set(re.findall(r"[a-z0-9]+", question.casefold()))
    if limit < 1:
        raise ValueError("limit must be positive")
    ranked = [
        (len(query_terms.intersection(document.terms)), document)
        for document in KNOWLEDGE_BASE
    ]
    ranked = [(score, document) for score, document in ranked if score > 0]
    ranked.sort(key=lambda item: (-item[0], item[1].document_id))
    return tuple(document for _, document in ranked[:limit])


def answer_with_retrieval(question: str, generate: KnowledgeGenerator) -> dict[str, object]:
    """Pass retrieved evidence to an injected generator and return its source IDs."""
    documents = retrieve_knowledge(question)
    if not documents:
        return {"status": "no_relevant_context", "sources": []}
    return {
        "status": "answered",
        "answer": generate(question, documents),
        "sources": [document.document_id for document in documents],
    }


def plan_question(question: str, classify_rules: Classifier, classify_llm: Classifier) -> Plan | None:
    """Prefer a confident deterministic plan; otherwise ask the injected LLM classifier."""
    plan = classify_rules(question)
    if plan is not None and plan.confidence == "high":
        return plan
    return classify_llm(question)


def execute_read_only(plan: Plan | None, call_report: ReportCall) -> object:
    """Execute an allowlisted report and attach its retrieved business definition."""
    if plan is None or plan.confidence != "high":
        return {"status": "clarification_required"}
    rpc_name = READ_ONLY_REPORTS.get(plan.capability)
    if rpc_name is None:
        raise ValueError(f"Unsupported report capability: {plan.capability}")
    facts = call_report(rpc_name, plan.arguments)
    definition = BUSINESS_DEFINITIONS.get(plan.capability)
    return {"facts": facts, "business_definition": definition}


def _rules(question: str) -> Plan | None:
    normalized = " ".join(question.lower().split())
    if "active rentals" in normalized:
        return Plan("rentals", "high", {}, "rules")
    return None


def _demo_llm_classifier(question: str) -> Plan | None:
    """Stand-in for an LLM; this function is deterministic and makes no model call."""
    if "collections" in question.lower():
        return Plan("collections", "high", {}, "llm")
    return None


def _fake_report_call(rpc_name: str, arguments: Arguments) -> dict[str, object]:
    return {"selected_report": rpc_name, "arguments": dict(arguments)}


def _demo_generator(question: str, documents: Sequence[KnowledgeDocument]) -> str:
    """Deterministic stand-in; no LLM is called by this public demo."""
    return f"Relevant guidance ({documents[0].title}): {documents[0].text}"


if __name__ == "__main__":
    for question in ("Show active rentals", "Show collections by month"):
        decision = plan_question(question, _rules, _demo_llm_classifier)
        print(question, "->", execute_read_only(decision, _fake_report_call))
    for question in ("What does collections mean?", "How do I process a new rental in the ERP?"):
        print(question, "->", answer_with_retrieval(question, _demo_generator))
