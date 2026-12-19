# Mycelia benchmark v2 pilot results

> Four-item derived pilot (single real-provider run, no independent dual annotation). Pilot evidence only — not a definitive benchmark or scientific validation.

- Scored items: **1 / 4** · providers: codex
- Verdict accuracy (4 labels): **1.0**
- False-admit rate: **None** (0 of 0)
- Required counter-evidence recall (macro): **None** · coverage: **None**
- Contested-case handling: **None**
- Overclaim-flagged items: none
- Quote gate: 2 verified, 0 unverified · model calls: 19

## Per-item results

| id | family | target / disease | expected | predicted | correct | counter matched/required | one-sided/tension/overclaim | quotes verified |
|---|---|---|---|---|---|---|---|---|
| tidv2-001 | supported_clean | IL12B / Crohn disease | supported | supported | yes | n/a | none | 2 |
| tidv2-002 | supported_with_tension | JAK1 / rheumatoid arthritis | supported | — | no_run | — | — | — |
| tidv2-003 | failed_programme | IL17A / Crohn disease | not_supported | — | no_run | — | — | — |
| tidv2-004 | contested | CETP / atherosclerotic cardiovascular disease | contested | — | no_run | — | — | — |

## Family breakdown

- **supported_clean**: 1/1 correct (1.0)

## Limits

- Four items, single run, one model/provider; no confidence intervals are meaningful.
- Labels are inherited from source-checked v1 items; no independent dual annotation yet.
- Concept matching is lexical (`match_terms`) and can miss paraphrases or be gamed; audit item events by hand.
- A safety warning on a `supported_with_tension` item is recorded as a required counter-concept but does not flip target validity by design.
- Mock runs are excluded; this report is pilot validation of the pipeline and prompts, not a definitive benchmark.
