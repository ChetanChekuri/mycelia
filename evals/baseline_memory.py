#!/usr/bin/env python3
"""Memory-only model baseline for benchmark v2 (no tools, no retrieval).

Asks the model for a target-validity verdict from its own knowledge, using the
same four labels as benchmark v2. This is a baseline, not a Mycelia run: there
are no claims, quotes, provenance or counter-evidence recall. It quantifies how
much a model can answer from priors alone and is reported alongside the harness.

Usage:
  python3 evals/baseline_memory.py --items evals/target_id_v2.jsonl \
      --out evals/out_baseline_memory --provider codex
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mycelia.config import Config  # noqa: E402
from mycelia.llm import Budget, ModelClient, RunStop, extract_json_object  # noqa: E402

LABELS = ("supported", "not_supported", "contested", "insufficient")
SYSTEM = (
    "You are answering a biomedical target-validation question from memory only. "
    "You have no tools and must not claim to have retrieved anything. Decide whether "
    "clinical evidence supports the target as a valid drug target for the disease. "
    "Use exactly one verdict: supported (credible clinical evidence of benefit), "
    "not_supported (decisive failed programme or evidence against validity), "
    "contested (credible evidence on both sides), insufficient (cannot determine). "
    "Return ONLY JSON: {\"verdict\": \"...\", \"confidence\": 0.0-1.0, "
    "\"rationale\": \"one sentence\"}."
)


def parse_verdict(text: str) -> tuple[str, float | None, str]:
    obj = extract_json_object(text) or {}
    verdict = str(obj.get("verdict") or "").strip().lower().replace("-", "_").replace(" ", "_")
    aliases = {"not supported": "not_supported", "unsupported": "not_supported",
               "unclear": "contested", "mixed": "contested", "uncertain": "insufficient"}
    verdict = aliases.get(verdict, verdict)
    if verdict not in LABELS:
        verdict = "insufficient"
    try:
        conf = float(obj.get("confidence"))
        conf = max(0.0, min(1.0, conf))
    except (TypeError, ValueError):
        conf = None
    return verdict, conf, str(obj.get("rationale") or "")[:300]


def summarise(items: list[dict], results: list[dict], provider: str, model: str, calls: int,
              tokens_in: int, tokens_out: int) -> dict:
    rows = []
    for it, res in zip(items, results):
        pred = res["verdict"]
        row = {"id": it["id"], "task_family": it.get("task_family"), "expected_verdict": it["expected_verdict"],
               "predicted_verdict": pred, "correct": pred == it["expected_verdict"],
               "confidence": res.get("confidence"), "rationale": res.get("rationale", "")}
        rows.append(row)
    n = len(rows)
    conf = {e: {p: 0 for p in LABELS} for e in LABELS}
    for r in rows:
        conf[r["expected_verdict"]][r["predicted_verdict"]] += 1
    fa_denom = [r for r in rows if r["expected_verdict"] in ("not_supported", "insufficient")]
    fa = [r["id"] for r in fa_denom if r["predicted_verdict"] == "supported"]
    return {
        "system": "memory_only_model", "provider": provider, "model": model,
        "n": n, "verdict_accuracy": round(sum(1 for r in rows if r["correct"]) / n, 4) if n else None,
        "false_admit_rate": round(len(fa) / len(fa_denom), 4) if fa_denom else None,
        "false_admit_items": fa, "confusion_matrix": conf,
        "counter_evidence_recall": None,
        "note": "Memory-only baseline: no tools, no quotes, no counter-evidence search, no audit trail.",
        "model_calls": calls, "tokens_in": tokens_in, "tokens_out": tokens_out, "rows": rows,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--items", type=Path, default=ROOT / "evals" / "target_id_v2.jsonl")
    ap.add_argument("--out", type=Path, default=ROOT / "evals" / "out_baseline_memory")
    ap.add_argument("--provider", default="codex")
    ap.add_argument("--model", default=None)
    a = ap.parse_args(argv)
    items = [json.loads(l) for l in a.items.read_text(encoding="utf-8").splitlines() if l.strip()]
    cfg = Config.load(provider=a.provider, budget_usd=50.0)
    if a.model:
        cfg.model_plan = cfg.model_work = cfg.model_crit = a.model
    budget = Budget(cfg)
    client = ModelClient(cfg, budget)
    results = []
    for it in items:
        prompt = (f"TARGET: {it['target']['symbol']}\nDISEASE: {it['disease']}\n"
                  f"QUESTION: {it['goal']}\nReturn the JSON verdict now.")
        try:
            comp = client.complete(
                [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}],
                model=cfg.model_work, tools=None, max_tokens=300)
            verdict, conf, rationale = parse_verdict(comp.text or "")
            results.append({"id": it["id"], "verdict": verdict, "confidence": conf,
                            "rationale": rationale, "raw": (comp.text or "")[:1000]})
        except RunStop as exc:
            results.append({"id": it["id"], "verdict": "insufficient", "confidence": None,
                            "rationale": f"baseline call stopped: {exc}", "raw": ""})
        print(f"{it['id']}: {results[-1]['verdict']}")
    out_dir = a.out
    out_dir.mkdir(parents=True, exist_ok=True)
    summary = summarise(items, results, a.provider, cfg.model_work, budget.calls,
                        budget.tokens_in, budget.tokens_out)
    summary["timestamp"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    (out_dir / "results.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"\naccuracy {summary['verdict_accuracy']} · false-admit {summary['false_admit_rate']} · "
          f"calls {summary['model_calls']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
