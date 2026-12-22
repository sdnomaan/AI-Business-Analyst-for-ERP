# Offline evaluation results

These are development evaluation results, not production answer-accuracy or user-adoption metrics.

## 50-question fixture-based evaluation

| Measure | Result |
| --- | ---: |
| High-confidence rules-only routes | 32/50 (64%) |
| Expected outcomes matched | 37/50 (74%) |
| Clarification outcomes | 5 |
| Refusal outcomes | 8 |
| Cases scored as `WRONG` by the evaluator | 0 |

The evaluation used deterministic ERP fixtures and did not invoke the LLM. The 32/50 figure is the number of questions routed confidently by deterministic rules without an LLM. The 37/50 figure is an expected-outcome match, not verified answer accuracy. Returned amounts were not compared with live ERP data. Available repository history does not establish that this evaluation set was blinded from rule development.

## English and Roman Urdu paraphrase check

A separate, one-time 20-question paraphrase check recorded 14 `CORRECT` and 6 `REFUSED`. One client-payments question was routed correctly but exposed a response-rendering issue. This was exploratory, not statistically representative or independently blinded.

## What remains unmeasured

- LLM fallback success rate and answer quality.
- Accuracy against live ERP source amounts.
- Performance on an independent, blinded test set.
- Usage or adoption by business owners. The first Supabase interaction rows were manual smoke tests.
- The separate local RAG-style prototype; its sample knowledge base and deterministic generator are illustrative, not production evaluation.
