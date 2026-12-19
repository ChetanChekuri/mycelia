"""Baselines, citations and comparison scoring. Offline: no network, no model calls."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))
sys.path.insert(0, str(ROOT))

import baselines  # noqa: E402
import run_eval  # noqa: E402
from unittest import mock  # noqa: E402
import citations  # noqa: E402
import score  # noqa: E402
from mycelia.config import Config  # noqa: E402
from mycelia.llm import Budget, BudgetExhausted, Completion, ProviderFailure, ToolCall  # noqa: E402

ANSWER = json.dumps({"answer": "supported", "statement": "Approved. See PMID: 12345678.",
                     "citations": ["PMID:12345678", "NCT01234567", "a textbook"], "blocking": "none"})


class FakeClient:
    """Stands in for ModelClient: scripted Completions, spend recorded in a real Budget."""

    def __init__(self, cfg, script):
        self.cfg, self.budget, self.script, self.calls = cfg, Budget(cfg), list(script), []

    def complete(self, messages, *, model=None, tools=None, max_tokens=None, **kw):
        self.calls.append({"messages": [dict(m) for m in messages], "tools": tools})
        item = self.script.pop(0)
        if isinstance(item, Exception):
            raise item
        self.budget.record(item.tokens_in, item.tokens_out)
        return item


class FakeResult:
    def __init__(self, text, ok=True):
        self.text, self.ok = text, ok

    def for_model(self):
        return self.text


class FakeRegistry:
    def __init__(self):
        self.called = []
        self.specs = {
            "literature": [{"name": "pubmed_search", "description": "search", "parameters":
                            {"properties": {"query": {"type": "string"}}}}],
            "target": [{"name": "pubmed_search", "description": "search", "parameters":
                        {"properties": {"query": {"type": "string"}}}},
                       {"name": "opentargets", "description": "assoc", "parameters": {"properties": {}}}],
            "clinical": [{"name": "trials", "description": "ct", "parameters": {"properties": {}}}],
        }

    def specs_for_role(self, role):
        return self.specs[role]

    def call(self, name, args):
        self.called.append((name, args))
        return FakeResult(f"result of {name}")


def comp(text="", calls=(), tin=100, tout=20):
    return Completion(text=text, tool_calls=list(calls), tokens_in=tin, tokens_out=tout)


def events_of(out):
    return [json.loads(l) for l in (Path(out) / "events.jsonl").read_text(encoding="utf-8").splitlines()]


def kinds(evs):
    return [e["kind"] for e in evs]


class BaselineTest(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.addCleanup(self.td.cleanup)
        self.out = Path(self.td.name) / "attempt-1"
        self.cfg = Config.load(provider="mock")

    def test_no_tools_writes_conclusion_and_scores_as_success(self):
        client = FakeClient(self.cfg, [comp(ANSWER)])
        rc = baselines.run_baseline(self.cfg, "no_tools", "Is X valid?", self.out, client=client)
        self.assertEqual(rc, 0)
        self.assertIsNone(client.calls[0]["tools"])
        self.assertIn("not_supported", client.calls[0]["messages"][0]["content"])
        evs = events_of(self.out)
        self.assertEqual(kinds(evs), ["run_start", "configuration", "conclusion", "usage", "run_stop"])
        c = next(e for e in evs if e["kind"] == "conclusion")
        self.assertEqual((c["answer"], c["status"], c["for"], c["against"], c["blocking"]),
                         ("supported", "accepted", [], [], ""))
        self.assertEqual(c["citations"], ["PMID:12345678", "NCT01234567", "a textbook"])
        u = next(e for e in evs if e["kind"] == "usage")
        self.assertEqual((u["calls"], u["tokens_in"], u["tokens_out"]), (1, 100, 20))
        self.assertIn(u["usage_kind"], ("reported", "estimated"))
        stop = evs[-1]
        self.assertFalse(stop["failed"])
        self.assertEqual(stop["budget"]["calls"], 1)
        self.assertEqual(score.attempt_status(self.out), "success")

    def test_no_tools_without_valid_answer_is_partial(self):
        client = FakeClient(self.cfg, [comp("I think maybe.")])
        self.assertEqual(baselines.run_baseline(self.cfg, "no_tools", "q", self.out, client=client), 0)
        evs = events_of(self.out)
        self.assertNotIn("conclusion", kinds(evs))
        self.assertEqual(score.attempt_status(self.out), "partial")

    def test_provider_failure_is_failed_and_quota_is_detected(self):
        client = FakeClient(self.cfg, [ProviderFailure("usage limit reached")])
        self.assertEqual(baselines.run_baseline(self.cfg, "no_tools", "q", self.out, client=client), 1)
        evs = events_of(self.out)
        self.assertTrue(evs[-1]["failed"])
        self.assertEqual(score.classify_attempt(evs), "quota")

    def test_plain_agent_runs_tool_then_concludes(self):
        reg = FakeRegistry()
        call = ToolCall(name="pubmed_search", args={"query": "TNF Crohn"})
        client = FakeClient(self.cfg, [comp("looking", [call]), comp(ANSWER)])
        rc = baselines.run_baseline(self.cfg, "plain_agent", "q", self.out, steps=4,
                                    client=client, registry=reg)
        self.assertEqual(rc, 0)
        self.assertEqual(reg.called, [("pubmed_search", {"query": "TNF Crohn"})])
        # union of the three roles, duplicates removed
        names = [t["name"] for t in client.calls[0]["tools"]]
        self.assertEqual(names, ["pubmed_search", "opentargets", "trials"])
        # tool result goes back as a user message, assistant turn before it
        second = client.calls[1]["messages"]
        self.assertEqual(second[-2]["role"], "assistant")
        self.assertIn("result of pubmed_search", second[-1]["content"])
        evs = events_of(self.out)
        self.assertEqual(kinds(evs), ["run_start", "configuration", "tool_call", "conclusion",
                                      "usage", "run_stop"])
        self.assertEqual(next(e for e in evs if e["kind"] == "usage")["calls"], 2)
        self.assertEqual(score.attempt_status(self.out), "success")

    def test_plain_agent_rejects_tool_outside_set(self):
        reg = FakeRegistry()
        client = FakeClient(self.cfg, [comp("", [ToolCall(name="rm_rf", args={})]), comp(ANSWER)])
        baselines.run_baseline(self.cfg, "plain_agent", "q", self.out, steps=3, client=client, registry=reg)
        self.assertEqual(reg.called, [])
        self.assertIn("outside", client.calls[1]["messages"][-1]["content"])

    def test_step_cap_is_partial_with_no_conclusion(self):
        reg = FakeRegistry()
        call = ToolCall(name="trials", args={})
        client = FakeClient(self.cfg, [comp("", [call]) for _ in range(3)])
        rc = baselines.run_baseline(self.cfg, "plain_agent", "q", self.out, steps=3,
                                    client=client, registry=reg)
        self.assertEqual(rc, 0)
        self.assertEqual(len(client.calls), 3)
        evs = events_of(self.out)
        self.assertNotIn("conclusion", kinds(evs))
        self.assertFalse(evs[-1]["failed"])
        self.assertEqual(evs[-1]["reason"], "step cap reached")
        self.assertEqual(score.attempt_status(self.out), "partial")

    def test_budget_exhausted_is_partial_not_failed(self):
        client = FakeClient(self.cfg, [BudgetExhausted("budget spent")])
        baselines.run_baseline(self.cfg, "plain_agent", "q", self.out, steps=3,
                               client=client, registry=FakeRegistry())
        evs = events_of(self.out)
        self.assertFalse(evs[-1]["failed"])
        self.assertEqual(score.attempt_status(self.out), "partial")

    def test_estimated_usage_kind(self):
        client = FakeClient(self.cfg, [comp(ANSWER)])
        client.budget.record_estimate()
        baselines.run_baseline(self.cfg, "no_tools", "q", self.out, client=client)
        u = next(e for e in events_of(self.out) if e["kind"] == "usage")
        self.assertEqual(u["usage_kind"], "estimated")

    def test_module_runs_from_repo_root_with_mock(self):
        r = subprocess.run([sys.executable, "-m", "evals.baselines", "--mode", "no_tools",
                            "--provider", "mock", "--out", str(self.out), "Is X valid?"],
                           cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr)
        evs = events_of(self.out)
        self.assertEqual(evs[0]["kind"], "run_start")
        self.assertEqual(evs[-1]["kind"], "run_stop")
        self.assertFalse(evs[-1]["failed"])

    def test_bad_provider_exits_2(self):
        self.assertEqual(baselines.main(["--mode", "no_tools", "--provider", "nope",
                                         "--out", str(self.out), "q"]), 2)


class CitationTest(unittest.TestCase):
    def test_extract(self):
        text = ("See PMID: 12345678 and PMID:2345678, pubmed.ncbi.nlm.nih.gov/34567890/ "
                "trial NCT01234567 (nct01234567), CHEMBL1201581 and chembl25, "
                "doi 10.1056/NEJMoa1234567. Also 10.1000/abc.def), plus PMID 123 too short.")
        ids = citations.extract_ids(text)
        self.assertEqual(ids, ["pmid:12345678", "pmid:2345678", "pmid:34567890", "nct:NCT01234567",
                               "chembl:CHEMBL1201581", "chembl:CHEMBL25", "doi:10.1056/nejmoa1234567",
                               "doi:10.1000/abc.def"])

    def test_extract_nothing(self):
        self.assertEqual(citations.extract_ids("a textbook, 2019"), [])

    def test_check_exists_true_false_none_and_urls(self):
        urls = []

        def fetch(url):
            urls.append(url)
            if "esummary" in url and "id=11111111" in url:
                return 200, {"result": {"uids": ["11111111"], "11111111": {"uid": "11111111"}}}
            if "esummary" in url:
                return 200, {"result": {"uids": [], "22222222": {"error": "cannot get document summary"}}}
            if "NCT00000001" in url:
                return 404, None
            if "chembl" in url:
                raise OSError("network down")
            if "doi.org" in url:
                return 200, {"responseCode": 1}
            return 200, {}

        ids = ["pmid:11111111", "pmid:22222222", "nct:NCT01234567", "nct:NCT00000001",
               "chembl:CHEMBL25", "doi:10.1000/x"]
        res = citations.check_exists(ids, fetch=fetch)
        got = {k: v["exists"] for k, v in res.items()}
        self.assertEqual(got, {"pmid:11111111": True, "pmid:22222222": False, "nct:NCT01234567": True,
                               "nct:NCT00000001": False, "chembl:CHEMBL25": None, "doi:10.1000/x": True})
        self.assertTrue(all(v["support"] is None for v in res.values()))
        self.assertIn("https://clinicaltrials.gov/api/v2/studies/NCT01234567", urls)
        self.assertIn("https://doi.org/api/handles/10.1000/x", urls)
        self.assertTrue(any("eutils.ncbi.nlm.nih.gov" in u and "esummary" in u for u in urls))
        s = citations.summarise(res, 1)
        self.assertEqual((s["citations_total"], s["citations_found"], s["citations_missing"],
                          s["citations_unchecked"], s["citations_unidentified"]), (6, 3, 2, 1, 1))

    def test_server_error_is_unknown_not_missing(self):
        res = citations.check_exists(["nct:NCT01234567"], fetch=lambda u: (503, None))
        self.assertIsNone(res["nct:NCT01234567"]["exists"])

    def test_cache_stores_answers_not_failures(self):
        with tempfile.TemporaryDirectory() as d:
            cache = Path(d) / "c.json"
            citations.check_exists(["nct:NCT01234567", "chembl:CHEMBL25"], cache_path=cache,
                                   fetch=lambda u: (200, {}) if "clinicaltrials" in u else (500, None))
            self.assertEqual(json.loads(cache.read_text(encoding="utf-8")), {"nct:NCT01234567": True})

            def boom(url):
                raise AssertionError("cache should answer")
            res = citations.check_exists(["nct:NCT01234567"], cache_path=cache, fetch=boom)
            self.assertTrue(res["nct:NCT01234567"]["exists"])

    def test_support_hook_is_unimplemented(self):
        self.assertIsNone(citations.verify_support({"id": "1"}, "claim"))


# ---- scoring fixtures --------------------------------------------------------

def item(i, expected):
    return {"id": i, "goal": f"goal {i}", "disease": "d", "target": {"symbol": "T"},
            "expected": expected, "target_aliases": [], "disease_aliases": []}


ITEMS = [item("a", "supported"), item("b", "not_supported"), item("c", "unclear"), item("d", "supported")]


def write_attempt(cfg_dir, it, answer, *, seconds=10, usage=None, budget=None, status="success",
                  statement="", cites=None):
    adir = cfg_dir / it["id"] / "r0" / "attempt-1"
    adir.mkdir(parents=True)
    ev = [{"kind": "run_start", "goal": it["goal"]}, {"kind": "configuration", "provider": "anthropic"}]
    if answer:
        c = {"kind": "conclusion", "answer": answer, "status": "accepted", "statement": statement}
        if cites is not None:
            c["citations"] = cites
        ev.append(c)
    if usage:
        ev.append({"kind": "usage", **usage})
    ev.append({"kind": "run_stop", "failed": False, **({"budget": budget} if budget else {})})
    (adir / "events.jsonl").write_text("\n".join(json.dumps(e) for e in ev) + "\n", encoding="utf-8")
    (adir / "manifest.json").write_text(json.dumps({"status": status, "seconds": seconds}), encoding="utf-8")


def make_config(root, key, mode):
    d = Path(root) / key
    d.mkdir(parents=True)
    (d / "config.json").write_text(json.dumps({"key": key, "config": {
        "mode": mode, "provider": "anthropic", "model": "m",
        "dataset": {"name": "ds", "sha256": "same"}}}), encoding="utf-8")
    return d


def usage(calls, tin, tout, kind):
    return {"calls": calls, "tokens_in": tin, "tokens_out": tout, "usage_kind": kind}


class ScoreMetricsTest(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.addCleanup(self.td.cleanup)
        self.root = Path(self.td.name)

    def config_a(self):
        d = make_config(self.root, "aaa", "no_tools")
        # a: right, b: serious error (supported but expected not_supported),
        # c: correct uncertainty, d: no run
        write_attempt(d, ITEMS[0], "supported", seconds=4, usage=usage(1, 100, 20, "reported"))
        write_attempt(d, ITEMS[1], "supported", seconds=6, usage=usage(1, 200, 20, "estimated"))
        write_attempt(d, ITEMS[2], "unclear", seconds=8)  # no usage at all
        return d

    def test_row_fields_and_metrics_with_denominators(self):
        res = score.score_config(ITEMS, self.config_a())
        rows = {r["id"]: r for r in res["rows"]}
        a, b, c, d = rows["a"], rows["b"], rows["c"], rows["d"]
        self.assertEqual((a["correct"], a["serious_error"], a["decisive"], a["completed"]),
                         (True, False, True, True))
        self.assertEqual((b["correct"], b["serious_error"]), (False, True))
        self.assertEqual((c["correct_uncertainty"], c["decisive"], c["serious_error"]), (True, False, False))
        self.assertFalse(d["completed"])
        self.assertEqual((a["seconds"], a["calls"], a["tokens_in"], a["tokens_out"], a["usage_kind"]),
                         (4, 1, 100, 20, "reported"))
        self.assertEqual((c["calls"], c["tokens_in"], c["usage_kind"]), (None, None, "unavailable"))
        m = res["metrics"]
        self.assertEqual(m["accuracy"], {"num": 2, "den": 3, "rate": 0.6667})
        self.assertEqual((m["serious_error_rate"]["num"], m["serious_error_rate"]["den"]), (1, 3))
        self.assertEqual((m["decisive_coverage"]["num"], m["decisive_coverage"]["den"]), (2, 3))
        self.assertEqual((m["completion_rate"]["num"], m["completion_rate"]["den"]), (3, 4))
        self.assertEqual((m["correct_uncertainty"]["num"], m["correct_uncertainty"]["den"]), (1, 1))
        self.assertEqual(m["median_seconds"], {"value": 6, "n": 3, "missing": 0})
        self.assertEqual(m["median_calls"], {"value": 1, "n": 2, "missing": 1})
        t = m["tokens_per_correct"]
        # rows a and b report tokens (340 total), c is missing (not zero); only a is correct
        self.assertEqual((t["total_tokens"], t["correct"], t["value"], t["missing"]), (340, 1, 340.0, 1))
        self.assertEqual(t["usage_kinds"], ["estimated", "reported"])
        self.assertIsNone(m["citations"])
        self.assertIsNone(a["citations_total"])
        md = score.to_markdown_all(score.score_all(ITEMS, self.root))
        self.assertIn("Serious-error rate", md)
        self.assertIn("1/3", md)

    def test_mycelia_usage_from_run_stop_snapshot(self):
        d = make_config(self.root, "myc", "mycelia")
        snap = {"calls": 12, "tokens_in": 5000, "tokens_out": 700, "estimated": 0}
        write_attempt(d, ITEMS[0], "supported", budget=snap)
        write_attempt(d, ITEMS[1], "not_supported", budget={**snap, "estimated": 3})
        write_attempt(d, ITEMS[2], "unclear", budget={"calls": 0, "tokens_in": 0, "tokens_out": 0, "estimated": 0})
        write_attempt(d, ITEMS[3], "supported")  # no budget snapshot
        rows = {r["id"]: r for r in score.score_config(ITEMS, d)["rows"]}
        self.assertEqual((rows["a"]["usage_kind"], rows["a"]["calls"], rows["a"]["tokens_in"]),
                         ("reported", 12, 5000))
        self.assertEqual(rows["b"]["usage_kind"], "estimated")
        self.assertEqual(rows["c"]["usage_kind"], "unavailable")
        self.assertEqual((rows["d"]["usage_kind"], rows["d"]["tokens_in"]), ("unavailable", None))

    def test_paired_table(self):
        a = self.config_a()
        b = make_config(self.root, "bbb", "plain_agent")
        write_attempt(b, ITEMS[0], "unclear")            # A right, B wrong
        write_attempt(b, ITEMS[1], "not_supported")      # A wrong, B right
        write_attempt(b, ITEMS[2], "unclear")            # both right
        write_attempt(b, ITEMS[3], "supported")          # A has no run: not both completed
        res = score.score_all(ITEMS, self.root)
        self.assertEqual(len(res["paired"]), 1)
        p = res["paired"][0]
        self.assertEqual((p["a"], p["b"]), ("aaa", "bbb"))
        self.assertEqual((p["both_completed"], p["a_correct"], p["b_correct"], p["both_correct"],
                          p["only_a"], p["only_b"], p["neither"]), (3, 2, 2, 1, 1, 1, 0))
        self.assertEqual((p["only_a_items"], p["only_b_items"]), (["a"], ["b"]))
        md = score.to_markdown_all(res)
        self.assertIn("Paired comparison", md)
        self.assertIn("Comparison across configs", md)

    def test_paired_skips_different_datasets(self):
        a = self.config_a()
        b = make_config(self.root, "bbb", "plain_agent")
        cfg = json.loads((b / "config.json").read_text(encoding="utf-8"))
        cfg["config"]["dataset"]["sha256"] = "other"
        (b / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
        self.assertEqual(score.score_all(ITEMS, self.root)["paired"], [])

    def test_citation_check_counts_and_default_off(self):
        d = make_config(self.root, "ccc", "no_tools")
        write_attempt(d, ITEMS[0], "supported", statement="Approved (PMID: 11111111).",
                      cites=["PMID:11111111", "NCT00000001", "CHEMBL25", "a textbook"])

        def fetch(url):
            if "esummary" in url:
                return 200, {"result": {"11111111": {"uid": "11111111"}}}
            if "clinicaltrials" in url:
                return 404, None
            raise OSError("down")

        off = score.score_config(ITEMS, d)
        self.assertIsNone(off["rows"][0]["citations_total"])
        on = score.score_config(ITEMS, d, cit={"check": True, "fetch": fetch, "cache_path": None})
        r = on["rows"][0]
        self.assertEqual((r["citations_total"], r["citations_found"], r["citations_missing"],
                          r["citations_unchecked"], r["citations_unidentified"]), (3, 1, 1, 1, 1))
        self.assertTrue(all(c["support"] is None for c in r["citation_detail"]))
        self.assertEqual(on["metrics"]["citations"]["citations_total"], 3)


class RunnerModesTest(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.addCleanup(self.td.cleanup)
        self.items = Path(self.td.name) / "items.jsonl"
        self.items.write_text(json.dumps(item("a", "supported")) + "\n", encoding="utf-8")
        self.out = Path(self.td.name) / "out"
        self.cmds = []

    def fake(self, cmd, log_path, timeout):
        self.cmds.append(cmd)
        adir = Path(cmd[cmd.index("--out") + 1])
        ev = [{"kind": "run_start", "goal": cmd[-1]}, {"kind": "conclusion", "answer": "supported",
              "status": "accepted"}, {"kind": "run_stop", "failed": False}]
        (adir / "events.jsonl").write_text("\n".join(json.dumps(e) for e in ev) + "\n", encoding="utf-8")
        log_path.write_text("ok", encoding="utf-8")
        return 0

    def run_mode(self, mode, *more):
        with mock.patch.object(run_eval, "run_command", self.fake), \
                mock.patch.object(run_eval, "git_info", lambda: {"commit": "abc", "dirty": False}):
            return run_eval.main(["--items", str(self.items), "--out", str(self.out), "--mode", mode,
                                  "--provider", "mock", *more])

    def test_baseline_modes_run_with_expected_command(self):
        for mode in ("no_tools", "plain_agent"):
            self.assertEqual(self.run_mode(mode, "--model", "m1", "--effort", "high", "--steps", "5"), 0)
        no_tools, plain = self.cmds
        self.assertEqual(no_tools[1:4], ["-m", "evals.baselines", "--mode"])
        self.assertEqual(no_tools[no_tools.index("--mode") + 1], "no_tools")
        self.assertEqual(no_tools[no_tools.index("--model") + 1], "m1")
        self.assertEqual(no_tools[no_tools.index("--effort") + 1], "high")
        self.assertNotIn("--steps", no_tools)
        self.assertEqual(plain[plain.index("--steps") + 1], "5")
        self.assertEqual(plain[-1], "goal a")
        keys = sorted(d.name for d in self.out.iterdir())
        self.assertEqual(len(keys), 2)
        for k in keys:
            m = json.loads((self.out / k / "a" / "r0" / "attempt-1" / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(m["status"], "success")

    def test_unknown_mode_still_rejected(self):
        self.assertEqual(self.run_mode("nope"), 2)


if __name__ == "__main__":
    unittest.main()
