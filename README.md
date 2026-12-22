# AI Business Analyst for ERP

A rules-first AI analyst for operational questions over ERP reporting data. This portfolio repository presents the system design, a sanitized routing example, and evaluation results. It does not contain the production backend, customer data, credentials, or live ERP results.

## Engineering highlights

- Deterministic intent routing and entity resolution for common ERP questions.
- Business-definition retrieval (RAG) to ground answers in agreed operational terminology.
- An LLM fallback for questions the deterministic rules cannot confidently resolve.
- Controlled, read-only report execution rather than model-generated SQL.
- Guardrails including validated operations, authorization checks, clarification workflows, and failure handling.
- Owner-scoped Supabase interaction metadata for reviewing question routes and outcomes.

## Architecture

```text
Owner question
    -> normalize and resolve context
    -> deterministic rules
       -> high-confidence plan: validate and call an allowlisted read-only report
       -> uncertain plan: use the LLM fallback or ask for clarification
    -> return a user-facing response
    -> persist masked question and routing metadata for review
```

The production service uses FastAPI, Supabase/PostgreSQL, and Render. The LLM proposes or clarifies intent; it does not write SQL. The public code sample in [`examples/guarded_router.py`](examples/guarded_router.py) is a small, synthetic illustration of the allowlisted routing pattern, not a copy of the production service.

## Evaluation snapshot

The [`evaluation/RESULTS.md`](evaluation/RESULTS.md) report documents the offline checks and their limitations. Key figures:

- 32 of 50 fixture-based questions took a high-confidence rules-only route (64%).
- 37 of 50 matched the evaluator's expected outcome; this is not verified answer accuracy.
- A separate 20-question English/Roman Urdu paraphrase check recorded 14 `CORRECT` and 6 `REFUSED`; it also exposed a renderer issue.

The 50-question evaluation did not invoke the LLM, so it does not measure LLM fallback performance. No live ERP amounts were checked as part of these offline evaluations.

## Run the illustrative example

Requires Python 3.10 or later; no third-party packages are needed.

```powershell
python examples/guarded_router.py
```

The example injects a fake LLM classifier and fake RPC function. It makes no network or database calls.

## Resume version

> Engineered and deployed a rules-first ERP AI analyst combining deterministic intent routing, entity resolution, business-definition RAG, guarded LLM fallback, and allowlisted read-only report execution. Implemented authorization checks, workflow state, and failure handling; 32/50 fixture-based evaluation questions took a high-confidence rules-only route.
