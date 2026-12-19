# Benchmark v2 independent annotation artifacts

**Dataset:** `evals/target_id_v2.jsonl` (8 items, frozen 2026-12-19, SHA-256 in `evals/target_id_v2_manifest.json`)
**Protocol:** `evals/BENCHMARK_V2_PROTOCOL.md`

## Process

Two independent annotator sessions were run without access to each other's outputs:
- **Annotator A:** `annotation_A.json` (independent-context agent session)
- **Annotator B:** `annotation_B.json` (independent-context agent session)
- **Adjudication:** `adjudication_final.json` (independent adjudicator agent; resolves concept placement and non-label disagreements, records agreement)

Both annotators labeled all 8 items from the candidate evidence and independently verified sources using public APIs where possible (openFDA/DailyMed, ChEMBL, ClinicalTrials.gov, Europe PMC). Agreement before adjudication:

- Verdict: **8/8 = 100%**, Cohen's κ = **1.0** (3 supported, 3 not_supported, 2 contested)
- Task family: **8/8 = 100%**, Cohen's κ = **1.0** (2 supported_clean, 1 supported_with_tension, 3 failed_programme, 2 contested)

Non-label disputes resolved by adjudication:
- prior-leakage risk raised to high for v2p-006/007/008 (notes telegraphed negative/contested status)
- v2p-007 confidence set to medium (obicetrapib/PREVAIL evidence evolving)
- concept placement harmonized: positive concepts in `supporting_concepts`; counter/failure concepts in `required_counter_concepts` with `flips_validity` true; safety-only warning on a supported drug has `flips_validity` false
- corrections: VEGFA/bevacizumab converted to full FDA approval for recurrent glioblastoma on 2017-12-05 (contested because OS was not improved and toxicity increased); obicetrapib received EU approval 2026-09-18 for LDL-C lowering with CV outcomes pending; CHEMBL5315119 is the upadacitinib hemihydrate record; IL17A primary trial anchor is PMID 22595313.

## Honest limits

These annotators are **independent-context AI agent sessions, not external human domain experts**. They reduce single-author bias and produce reproducible label/concept artifacts, but they do not replace external clinical/domain peer review. Famous targets make prior leakage high; the memory-only baseline scored 7/8 on the draft version of these items (same labels), confirming that this pilot set is not contamination-resistant. The frozen dataset is an 8-item pilot/main-run benchmark, not a comprehensive benchmark.
