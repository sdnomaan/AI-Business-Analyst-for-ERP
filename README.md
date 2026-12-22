# AI Business Analyst for ERP

A rules-first AI analyst for operational questions over ERP reporting data. This public portfolio presents the engineering approach, a sanitized code example, and evaluation results. It intentionally excludes the production backend, customer data, credentials, and live ERP results.

## Engineering highlights

- Deterministic intent routing, entity resolution, and clarification workflows.
- A curated business-capability and metric glossary used to ground report definitions (RAG-style retrieval).
- A guarded LLM fallback for questions that deterministic rules cannot confidently resolve.
- Validated, allowlisted, read-only report execution; the model cannot write or execute SQL.
- Authorization checks, workflow state, and explicit failure handling.
- Owner-scoped Supabase interaction metadata for post-deployment route and outcome review.

The business-definition grounding is a curated lookup keyed by the resolved capability or metric. It is not a vector database or embedding search; the relevant definition is attached to the report response so the owner can see which business meaning was applied.

## Architecture

```text
Owner question
    -> normalize question and resolve context
    -> deterministic rules and capability registry
       -> high-confidence plan: validate and call an allowlisted read-only report
       -> uncertain plan: LLM routing fallback or clarification
    -> retrieve the matching business definition
    -> render report facts with the definition
    -> persist masked question and routing metadata for review
```

The deployed service uses FastAPI, Supabase/PostgreSQL, and Render. The LLM only proposes a typed report intent and arguments; server-side validation and authorization happen before the database call. The public code sample in [`examples/guarded_router.py`](examples/guarded_router.py) is synthetic and demonstrates the pattern, not the production backend.

## Evaluation snapshot

See [`evaluation/RESULTS.md`](evaluation/RESULTS.md) for counts and limitations:

- 32/50 fixture-based questions took a high-confidence rules-only route (64%).
- 37/50 matched the evaluator's expected outcome; this is not verified answer accuracy.
- A separate 20-question English/Roman Urdu paraphrase check recorded 14 `CORRECT` and 6 `REFUSED`, and exposed a renderer issue.

The 50-question evaluation did not invoke the LLM, so it does not measure LLM fallback performance. The offline fixtures were not checked against live ERP amounts.

## Run the sanitized example

Requires Python 3.10 or later. No third-party packages, network access, credentials, or database are needed.

```powershell
python examples/guarded_router.py
python -m unittest discover -s examples -p "test_*.py"
```

The example injects a deterministic stand-in for the LLM classifier and a fake report function. It demonstrates glossary retrieval and allowlisted dispatch without making real model or database calls.

## Resume version

> Engineered and deployed a rules-first ERP AI analyst combining deterministic intent routing, entity resolution, business-definition retrieval (RAG-style grounding), guarded LLM fallback, and allowlisted read-only report execution. Implemented SQL safeguards, authorization checks, workflow state, and failure handling.
>
> In a 50-question fixture-based offline evaluation with the LLM disabled, rules handled 32/50 questions; 37/50 matched expected outcomes, with 5 clarifications, 8 refusals, and none labeled `WRONG` by the evaluator.
