import unittest

from guarded_router import Plan, execute_read_only, plan_question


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


if __name__ == "__main__":
    unittest.main()
