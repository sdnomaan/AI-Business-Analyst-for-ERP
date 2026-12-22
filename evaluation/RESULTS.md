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

The evaluation used deterministic ERP fixtures. The LLM was not invoked, and returned amounts were not compared with live ERP data. "Expected outcomes matched" describes the evaluator's routing/outcome score; it must not be presented as verified answer accuracy. The available repository history does not establish that the set was blinded from rule development.

## English and Roman Urdu paraphrase check

A separate, one-time 20-question paraphrase check recorded 14 `CORRECT` and 6 `REFUSED`. One client-payments question was routed correctly but exposed a response-rendering issue. This was an exploratory check, not a statistically representative or independently blinded evaluation.

## What remains unmeasured

- LLM fallback success rate and answer quality.
- Accuracy against live ERP source amounts.
- Performance on an independent, blinded test set.
- Usage or adoption by business owners. The first Supabase interaction rows were manual smoke tests.
