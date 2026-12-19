"""Unit tests for the Mycelia harness.

Stdlib only, to match the package: `py -m unittest discover -s tests`.

These cover the parts where a silent regression would be expensive and
invisible — argument validation, the steering queue's ordering guarantees,
JSON salvage from sloppy model output, and above all the critic's
deterministic gates, which are the component that decides what is allowed
to become a fact. Nothing here touches the network.
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from mycelia.agents import Critic
from mycelia.blackboard import Artifact, Blackboard, Provenance, Question
from mycelia.llm import extract_json_object, parse_json_tool_calls
from mycelia.steering import SteeringQueue
from mycelia.tools.chem import smiles_plausible
from mycelia.tools.registry import ToolRegistry, ToolResult, validate


# ======================================================================
# argument validation
# ======================================================================

SCHEMA = {
    "type": "object",
    "properties": {
        "query": {"type": "string"},
        "limit": {"type": "integer", "minimum": 1, "maximum": 50, "default": 10},
        "phase": {"type": "string", "enum": ["1", "2", "3", "ANY"]},
        "ids": {"type": "array"},
        "strict": {"type": "boolean"},
    },
    "required": ["query"],
}


class TestValidate(unittest.TestCase):
    def test_coerces_int_like_string(self):
        clean, problems = validate(SCHEMA, {"query": "x", "limit": " 7 "})
        self.assertEqual(clean["limit"], 7)
        self.assertEqual(problems, [])

    def test_clamps_to_bounds(self):
        clean, _ = validate(SCHEMA, {"query": "x", "limit": 9999})
        self.assertEqual(clean["limit"], 50)
        clean, _ = validate(SCHEMA, {"query": "x", "limit": 0})
        self.assertEqual(clean["limit"], 1)

    def test_applies_default(self):
        clean, _ = validate(SCHEMA, {"query": "x"})
        self.assertEqual(clean["limit"], 10)

    def test_promotes_scalar_to_array(self):
        clean, _ = validate(SCHEMA, {"query": "x", "ids": "CHEMBL25"})
        self.assertEqual(clean["ids"], ["CHEMBL25"])

    def test_unknown_key_dropped_and_reported(self):
        clean, problems = validate(SCHEMA, {"query": "x", "nope": 1})
        self.assertNotIn("nope", clean)
        self.assertTrue(any("nope" in p for p in problems))

    def test_missing_required_reported(self):
        _, problems = validate(SCHEMA, {"limit": 3})
        self.assertTrue(any("query" in p for p in problems))

    def test_enum_rejected(self):
        clean, problems = validate(SCHEMA, {"query": "x", "phase": "7"})
        self.assertNotIn("phase", clean)
        self.assertTrue(any("one of" in p for p in problems))

    def test_non_dict_args(self):
        clean, problems = validate(SCHEMA, ["not", "a", "dict"])
        self.assertEqual(clean, {})
        self.assertTrue(problems)


# ======================================================================
# steering
# ======================================================================


class TestSteeringQueue(unittest.TestCase):
    def setUp(self):
        self.q = SteeringQueue()

    def test_pending_drains_once(self):
        self.q.push("steer", "look at kinases")
        self.assertTrue(self.q.has_pending())
        first = self.q.drain_pending()
        self.assertEqual(len(first), 1)
        self.assertEqual(self.q.drain_pending(), [])

    def test_constraints_persist_across_drains(self):
        self.q.push("constrain", "reviewed UniProt entries only")
        self.q.drain_pending()
        self.q.drain_pending()
        self.assertEqual(len(self.q.constraints()), 1)

    def test_focus_is_replaced_not_accumulated(self):
        self.q.push("focus", "selectivity")
        self.q.push("focus", "tractability")
        self.assertIsNotNone(self.q.focus())
        self.assertIn("tractability", self.q.focus().text)

    def test_clear_focus(self):
        self.q.push("focus", "selectivity")
        self.q.clear_focus()
        self.assertIsNone(self.q.focus())

    def test_asks_drain_separately_from_pending(self):
        self.q.push("ask", "what have we admitted?")
        self.assertEqual(len(self.q.drain_asks()), 1)
        self.assertEqual(self.q.drain_asks(), [])

    def test_drop_constraint(self):
        d = self.q.push("constrain", "no predicted structures")
        self.assertTrue(self.q.drop_constraint(d.id))
        self.assertEqual(self.q.constraints(), [])
        self.assertFalse(self.q.drop_constraint(99999))

    def test_unknown_kind_rejected(self):
        with self.assertRaises(ValueError):
            self.q.push("explode", "x")


# ======================================================================
# JSON salvage from model output
# ======================================================================


class TestToolCallParsing(unittest.TestCase):
    def test_plain_tool_call(self):
        calls = parse_json_tool_calls('{"tool": "pubmed_search", "args": {"query": "LRRK2"}}')
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0].name, "pubmed_search")
        self.assertEqual(calls[0].args["query"], "LRRK2")

    def test_accepts_name_and_arguments_aliases(self):
        calls = parse_json_tool_calls('{"name": "uniprot_entry", "arguments": {"accession": "Q5S007"}}')
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0].name, "uniprot_entry")

    def test_ignores_prose_around_the_json(self):
        text = 'Let me look that up.\n{"tool": "rcsb_entry", "args": {"pdb_id": "8TXZ"}}\nDone.'
        calls = parse_json_tool_calls(text)
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0].args["pdb_id"], "8TXZ")

    def test_braces_inside_strings_do_not_break_matching(self):
        text = '{"tool": "pubmed_search", "args": {"query": "a } brace"}}'
        calls = parse_json_tool_calls(text)
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0].args["query"], "a } brace")

    def test_duplicate_calls_deduped(self):
        one = '{"tool": "pubmed_search", "args": {"query": "LRRK2"}}'
        calls = parse_json_tool_calls(one + "\n" + one)
        self.assertEqual(len(calls), 1)

    def test_no_json_returns_empty(self):
        self.assertEqual(parse_json_tool_calls("I will search PubMed next."), [])

    def test_extract_json_object(self):
        obj = extract_json_object('prose {"verdict": "admit", "confidence": 0.9} more')
        self.assertEqual(obj["verdict"], "admit")
        self.assertIsNone(extract_json_object("no object here"))


# ======================================================================
# provenance and the blackboard
# ======================================================================


def finding(summary="a sufficiently long finding summary for the gate", **data):
    """An artifact that passes every gate unless a test says otherwise."""
    return Artifact(
        kind="finding",
        title="t",
        data={"summary": summary, **data},
        provenance=Provenance(agent="target", tool="pubmed_search", source="https://x/"),
    )


class TestProvenance(unittest.TestCase):
    def test_tool_backed_is_grounded(self):
        self.assertTrue(Provenance(agent="a", tool="uniprot_entry").grounded)

    def test_model_assertion_is_not_grounded(self):
        self.assertFalse(Provenance(agent="a", tool="model_assertion").grounded)
        self.assertFalse(Provenance(agent="a", tool="").grounded)


class TestBlackboard(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.bb = Blackboard("find a target", Path(self._tmp.name))

    def tearDown(self):
        self.bb.close()
        self._tmp.cleanup()

    def test_seed_questions_dedupes_case_insensitively(self):
        self.bb.seed_questions(["Is LRRK2 tractable?", "is lrrk2 tractable?"])
        self.assertEqual(len(self.bb.frontier), 1)

    def test_claim_then_release_returns_to_open(self):
        self.bb.seed_questions(["q one"])
        claimed = self.bb.claim_questions(1)
        self.assertEqual(len(claimed), 1)
        self.assertEqual(self.bb.claim_questions(1), [], "a claimed question must not be handed out twice")
        self.bb.release_question(claimed[0].id)
        self.assertEqual(len(self.bb.claim_questions(1)), 1)

    def test_close_question_removes_it_from_supply(self):
        self.bb.seed_questions(["q one"])
        q = self.bb.claim_questions(1)[0]
        self.bb.close_question(q.id)
        self.bb.release_question(q.id)
        self.assertEqual(self.bb.claim_questions(1), [])

    def test_reprioritise_counts_matches(self):
        self.bb.seed_questions(["kinase selectivity", "trial precedent"])
        self.assertEqual(self.bb.reprioritise("kinase"), 1)
        self.assertEqual(self.bb.reprioritise("nothing matches this"), 0)

    def test_add_returns_artifact_with_id_and_records_it(self):
        art = self.bb.add(finding())
        self.assertTrue(art.id)
        self.assertIn(art.id, self.bb.artifacts)

    def test_events_are_written_to_disk(self):
        self.bb.add(finding())
        log = Path(self._tmp.name) / "events.jsonl"
        self.assertTrue(log.exists())
        self.assertGreater(len(log.read_text(encoding="utf-8").strip().splitlines()), 1)


# ======================================================================
# the critic's deterministic gates — the important ones
# ======================================================================


class TestHardGates(unittest.TestCase):
    def setUp(self):
        self.critic = Critic(client=None, cfg=None)   # gates never touch either

    def gate(self, art):
        return self.critic._hard_gates(art)

    def test_good_finding_passes_through_to_the_model(self):
        verdict, _, _ = self.gate(finding())
        self.assertIsNone(verdict, "a clean finding must reach the model gate")

    def test_empty_result_is_deferred_not_admitted(self):
        """The regression this gate exists for: a search that matched nothing
        was being laundered into an admitted finding."""
        art = finding(
            summary="no PubMed hits for 'some query' (total=0)",
            from_empty_result=True,
        )
        verdict, score, reason = self.gate(art)
        self.assertEqual(verdict, "defer")
        self.assertLess(score, 0.3)
        self.assertIn("matched nothing", reason)

    def test_empty_flag_absent_means_no_empty_gate(self):
        art = finding(from_empty_result=False)
        self.assertIsNone(self.gate(art)[0])

    def test_auto_harvested_raw_output_is_deferred_not_admitted(self):
        art = finding(auto_harvested=True)
        verdict, score, reason = self.gate(art)
        self.assertEqual(verdict, "defer")
        self.assertLess(score, 0.3)
        self.assertIn("auto-harvested", reason)

    def test_model_assertion_rejected_for_free(self):
        art = finding()
        art.provenance = Provenance(agent="target", tool="model_assertion")
        verdict, score, _ = self.gate(art)
        self.assertEqual(verdict, "reject")
        self.assertEqual(score, 0.0)

    def test_too_short_rejected(self):
        self.assertEqual(self.gate(finding(summary="yes"))[0], "reject")

    def test_refusal_rejected(self):
        art = finding(summary="I cannot provide information about that compound at all.")
        self.assertEqual(self.gate(art)[0], "reject")

    def test_invalid_smiles_candidate_rejected(self):
        art = Artifact(
            kind="candidate",
            title="c",
            data={"smiles_valid": False, "smiles_note": "unbalanced rings"},
            provenance=Provenance(agent="chem", tool="chembl_activities"),
        )
        verdict, _, reason = self.gate(art)
        self.assertEqual(verdict, "reject")
        self.assertIn("SMILES", reason)

    def test_ungrounded_candidate_deferred(self):
        art = Artifact(
            kind="candidate",
            title="c",
            data={"smiles_valid": True},
            provenance=Provenance(agent="chem", tool=""),
        )
        self.assertEqual(self.gate(art)[0], "defer")

    def test_gates_are_free(self):
        """No gate may spend a model call — that ordering is the whole economics."""
        before = self.critic.model_calls
        for art in (finding(from_empty_result=True), finding(summary="no")):
            self.gate(art)
        self.assertEqual(self.critic.model_calls, before)


# ======================================================================
# tool results
# ======================================================================


class TestToolResult(unittest.TestCase):
    def test_empty_result_is_flagged_to_the_worker(self):
        r = ToolResult(ok=True, empty=True, summary="0 matching trials", tool="clinicaltrials_search")
        self.assertIn("matched nothing", r.for_model())

    def test_normal_result_carries_no_warning(self):
        r = ToolResult(ok=True, summary="3 trials", tool="clinicaltrials_search")
        self.assertNotIn("matched nothing", r.for_model())

    def test_error_result_reads_as_an_error(self):
        r = ToolResult(ok=False, error="404", tool="rcsb_entry")
        self.assertIn("ERROR", r.for_model())

    def test_empty_defaults_false(self):
        self.assertFalse(ToolResult(ok=True).empty)


# ======================================================================
# registry
# ======================================================================


class TestRegistry(unittest.TestCase):
    def setUp(self):
        self.reg = ToolRegistry()

        @self.reg.add(
            name="echo",
            category="test",
            roles=("chem",),
            description="echo back",
            parameters={
                "type": "object",
                "properties": {"text": {"type": "string"}},
                "required": ["text"],
            },
        )
        def _echo(text: str) -> ToolResult:
            return ToolResult(ok=True, summary=text)

        @self.reg.add(
            name="boom",
            category="test",
            roles=("chem",),
            description="always raises",
            parameters={"type": "object", "properties": {}},
        )
        def _boom() -> ToolResult:
            raise RuntimeError("detonated")

    def test_role_scoping(self):
        self.assertTrue(self.reg.for_role("chem"))
        self.assertEqual(self.reg.for_role("clinical"), [])

    def test_call_works(self):
        r = self.reg.call("echo", {"text": "hello"})
        self.assertTrue(r.ok)
        self.assertEqual(r.summary, "hello")

    def test_unknown_tool_returns_error_rather_than_raising(self):
        r = self.reg.call("no_such_tool", {})
        self.assertFalse(r.ok)
        self.assertIn("no such tool", r.error)

    def test_raising_tool_is_contained(self):
        """One bad tool call must kill one job, never the run."""
        r = self.reg.call("boom", {})
        self.assertFalse(r.ok)
        self.assertTrue(r.error)

    def test_bad_arguments_rejected_before_the_tool_runs(self):
        r = self.reg.call("echo", {})          # missing required 'text'
        self.assertFalse(r.ok)
        self.assertIn("invalid arguments", r.error)

    def test_specs_are_json_schema_shaped(self):
        spec = self.reg.specs_for_role("chem")[0]
        self.assertIn("name", spec)
        self.assertIn("parameters", spec)


# ======================================================================
# chemistry helpers
# ======================================================================


class TestSmiles(unittest.TestCase):
    def test_accepts_a_real_molecule(self):
        ok, _ = smiles_plausible("CC(=O)Oc1ccccc1C(=O)O")      # aspirin
        self.assertTrue(ok)

    def test_rejects_unbalanced_parentheses(self):
        ok, why = smiles_plausible("CC(=O")
        self.assertFalse(ok)
        self.assertTrue(why)

    def test_rejects_empty(self):
        self.assertFalse(smiles_plausible("")[0])

    def test_rejects_obvious_prose(self):
        self.assertFalse(smiles_plausible("a small molecule inhibitor")[0])


# ======================================================================
# role routing
# ======================================================================


class TestRoleRouting(unittest.TestCase):
    """Scored, not first-match: 'small-molecule' must not steal a question
    that is plainly about target selection."""

    def setUp(self):
        from mycelia.loop import Harness
        self.route = Harness._role_for.__get__(object.__new__(Harness), Harness)

    def test_target_question(self):
        self.assertEqual(
            self.route("Which protein targets have the strongest genetic association?"),
            "target",
        )

    def test_structure_question(self):
        self.assertEqual(self.route("Is there a crystal structure or PDB entry?"), "structure")

    def test_chem_question(self):
        self.assertEqual(self.route("What compounds have IC50 below 100 nM in ChEMBL?"), "chem")

    def test_clinical_question(self):
        self.assertEqual(self.route("Has any phase 2 trial reported an endpoint?"), "clinical")

    def test_literature_fallback(self):
        self.assertEqual(self.route("Summarise what is known."), "literature")


if __name__ == "__main__":
    unittest.main(verbosity=2)
