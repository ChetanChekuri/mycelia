# Benchmark v2.1 annotation artifacts (less prior-leakage extension)

**Dataset:** the 6 new items (`v2p-009`–`v2p-014`) appended to the frozen v2 set to form `evals/target_id_v2_1.jsonl` (14 items, frozen 2026-12-19, manifest `evals/target_id_v2_1_manifest.json`, SHA-256 `c26cd0a2cfa39327…`).
**Protocol:** `evals/BENCHMARK_V2_PROTOCOL.md`

## Process

Two independent annotator agent sessions labeled the six candidates in
`evals/v2_1_candidate_evidence.json` without access to each other's output:

- **Annotator A:** `annotation_A.json` (independent-context AI agent session)
- **Annotator B:** `annotation_B.json` (independent-context AI agent session)
- **Adjudication:** `adjudication_final.json` (Mycelia build orchestrator; unioned
  concept match terms and deduplicated anchors; no label disputes required resolution)

Both annotators independently verified labels, PubMed abstracts and
ClinicalTrials.gov/ChEMBL/GWAS records and agreed on **6/6 verdicts (100%, Cohen's
κ = 1.0)** and **6/6 task families (100%, κ = 1.0)**:

| id | target / disease | family | expected verdict |
|---|---|---|---|
| v2p-009 | TSLP / severe asthma | supported_clean | supported |
| v2p-010 | EZH2 / follicular lymphoma | supported_clean | supported |
| v2p-011 | FGFR2 / cholangiocarcinoma | supported_clean | supported |
| v2p-012 | IDH1 / acute myeloid leukemia | supported_with_tension | supported (boxed warning for differentiation syndrome, `flips_validity=false`) |
| v2p-013 | LOXL2 / idiopathic pulmonary fibrosis | failed_programme | not_supported |
| v2p-014 | TREM2 / Alzheimer's disease | contested | contested (strong R47H genetics vs negative phase 2 AL002 trial) |

Key adjudicator corrections: concept terms were unioned, label anchors were
deduplicated by source, and the TREM2/AL002 case was placed in `contested`
because strong human genetics (R47H, odds ratio ~2.9) conflicts with a failed,
target-engaged phase 2 trial (CDR-SB miss at all doses; long-term extension
terminated) — matching the protocol's "strong genetics with failed clinical
programme" example.

## Why this is an extension

The original frozen 8-item v2 set is prior-leakage-prone: a memory-only baseline
scored 7/8. The six new items were chosen to be less memory-resident (including
2024–2026 clinical results), cover all four families, and include concrete
positive, safety-tension, failed-programme and contested cases. They were
annotated only after selection, and the v2.1 combined dataset leaves the
original 8 item lines byte-identical.

## Honest limits

These annotators are **independent-context AI agent sessions, not external human
domain experts**. The two annotators agreed before adjudication, which shows
reproducibility but does not replace external clinical/domain peer review. Six
new items (14 total) is still small; lexical concept matching remains imperfect,
and no benchmark can rule out prior exposure of the model to published results.
Remaining major gaps: external human adjudication, a larger holdout set, and
prospective/wet-lab validation.
