# AI Business Analyst for ERP

A rules-first AI analyst for operational questions over ERP reporting data. This public portfolio presents the engineering approach, a sanitized code example, and evaluation results. It intentionally excludes the production backend, customer data, credentials, and live ERP results.

## Engineering highlights

- Deterministic intent routing, entity resolution, and clarification workflows.
- Built RAG (embeddings + LLM) into the deployed assistant to answer glossary and ERP onboarding questions.
- A guarded LLM fallback for questions that deterministic rules cannot confidently resolve.
- Validated, allowlisted, read-only report execution; the model cannot write or execute SQL.
- Authorization checks, workflow state, and explicit failure handling.
- Owner-scoped Supabase interaction metadata for post-deployment route and outcome review.

In production, curated business definitions are also selected by the resolved capability or metric and attached to report responses.

## Architecture

```text
Owner question
    -> normalize question and resolve context
    -> deterministic rules and capability registry
       -> high-confidence plan: validate and call an allowlisted read-only report
       -> uncertain plan: LLM routing fallback or clarification
    -> look up the matching curated business definition
    -> render report facts with the definition
    -> persist masked question and routing metadata for review
```

The diagram shows the report-question path. The deployed service uses FastAPI, Supabase/PostgreSQL, and Render. For report questions, the LLM only proposes a typed report intent and arguments; server-side validation and authorization happen before the database call.

## Public code sample

[`examples/guarded_router.py`](examples/guarded_router.py) is a simplified, synthetic example, not the production backend. It demonstrates guarded report routing and retrieval over sample business definitions and an ERP onboarding workflow. It uses keyword matching and a stand-in generator, with no embeddings, real LLM calls, or database.

Requires Python 3.10 or later. No third-party packages, network access, or credentials are needed.

```powershell
python examples/guarded_router.py
python -m unittest discover -s examples -p "test_*.py"
```

## Evaluation snapshot

See [`evaluation/RESULTS.md`](evaluation/RESULTS.md) for counts and limitations:

- 32/50 fixture-based questions took a high-confidence rules-only route (64%).
- 37/50 matched the evaluator's expected outcome; this is not verified answer accuracy.
- A separate 20-question English/Roman Urdu paraphrase check recorded 14 `CORRECT` and 6 `REFUSED`, and exposed a renderer issue.

The 50-question evaluation did not invoke the LLM, so it does not measure LLM fallback performance. The offline fixtures were not checked against live ERP amounts. RAG retrieval and answer quality have not been measured.
