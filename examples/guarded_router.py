"""Synthetic example of business-definition retrieval and guarded report execution."""

from dataclasses import dataclass
from typing import Callable, Literal, Mapping

Confidence = Literal["high", "medium", "low"]
Source = Literal["rules", "llm"]
Arguments = Mapping[str, object]
Classifier = Callable[[str], "Plan | None"]
ReportCall = Callable[[str, Arguments], object]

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


if __name__ == "__main__":
    for question in ("Show active rentals", "Show collections by month"):
        decision = plan_question(question, _rules, _demo_llm_classifier)
        print(question, "->", execute_read_only(decision, _fake_report_call))
