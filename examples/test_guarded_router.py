import unittest

from guarded_router import (
    Plan,
    answer_with_retrieval,
    execute_read_only,
    plan_question,
    retrieve_knowledge,
)


class GuardedRouterTests(unittest.TestCase):
    def test_confident_rule_plan_skips_llm_and_attaches_definition(self):
        llm_calls = []
        plan = Plan("rentals", "high", {}, "rules")
        selected = plan_question("active rentals", lambda _: plan, lambda q: llm_calls.append(q))
        result = execute_read_only(selected, lambda rpc, args: {"count": 3})

        self.assertEqual(llm_calls, [])
        self.assertEqual(result["facts"], {"count": 3})
        self.assertIn("agreements", result["business_definition"])

    def test_uncertain_rule_plan_uses_llm_fallback(self):
        llm_plan = Plan("collections", "high", {}, "llm")
        selected = plan_question(
            "collections by month",
            lambda _: Plan("collections", "low", {}, "rules"),
            lambda _: llm_plan,
        )

        self.assertIs(selected, llm_plan)

    def test_unknown_capability_cannot_execute(self):
        plan = Plan("arbitrary", "high", {}, "llm")
        with self.assertRaises(ValueError):
            execute_read_only(plan, lambda rpc, args: None)

    def test_non_high_confidence_plan_requests_clarification(self):
        plan = Plan("rentals", "medium", {}, "llm")
        self.assertEqual(
            execute_read_only(plan, lambda rpc, args: None),
            {"status": "clarification_required"},
        )

    def test_retrieval_finds_erp_onboarding_guidance(self):
        documents = retrieve_knowledge("How do I process a new rental in the ERP?")
        self.assertEqual(documents[0].document_id, "guide-new-rental")

    def test_rag_passes_retrieved_context_and_returns_source_ids(self):
        seen = []

        def generate(question, documents):
            seen.extend(documents)
            return documents[0].text

        result = answer_with_retrieval("What does collections mean?", generate)
        self.assertEqual(result["status"], "answered")
        self.assertEqual(result["sources"], ["definition-collections"])
        self.assertEqual(seen[0].document_id, "definition-collections")

    def test_rag_does_not_generate_without_retrieved_context(self):
        calls = []
        result = answer_with_retrieval("unrelated xyzzy", lambda q, docs: calls.append(q))
        self.assertEqual(result, {"status": "no_relevant_context", "sources": []})
        self.assertEqual(calls, [])


if __name__ == "__main__":
    unittest.main()
