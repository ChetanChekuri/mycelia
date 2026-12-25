"""Committed runs must keep verifying under newer ledger schemas.

Schema 2 changed how a group is scored and what the summary records. Those
changes must not reach a run recorded by an earlier version: `--audit` replays
each run under the schema that wrote it, so every committed run still verifies.
A bundled run that stops verifying is a release blocker, because the README and
the investor materials tell readers to audit the JAK1 showcase by its audit id.
"""

import unittest
from pathlib import Path

from mycelia.evidence import LEDGER_SCHEMA, audit_run

REPO = Path(__file__).resolve().parent.parent


def _committed_runs():
    return sorted(
        p.parent for p in REPO.rglob("evidence.json")
        if (p.parent / "events.jsonl").is_file()
    )


class TestCommittedRunsStillAudit(unittest.TestCase):
    def test_showcase_audits_clean(self):
        run = REPO / "showcase" / "jak1-crohn"
        self.assertTrue(run.is_dir(), "the bundled JAK1 showcase is missing")
        result = audit_run(run)
        self.assertTrue(
            result.get("ok"),
            f"the bundled showcase no longer audits: {result.get('problems')}",
        )

    def test_every_committed_run_audits_clean(self):
        runs = _committed_runs()
        self.assertGreater(len(runs), 0, "no committed runs were found to audit")
        failures = []
        for run in runs:
            result = audit_run(run)
            if not result.get("ok"):
                failures.append((str(run.relative_to(REPO)), result.get("problems")))
        self.assertEqual(failures, [], f"{len(failures)} committed run(s) fail --audit")

    def test_older_schema_runs_replay_under_their_own_schema(self):
        """A schema 1 ledger must not gain schema 2's summary fields on replay."""
        import json

        run = REPO / "showcase" / "jak1-crohn"
        stored = json.loads((run / "evidence.json").read_text(encoding="utf-8"))
        self.assertEqual(stored["schema_version"], 1)
        self.assertNotIn("quotes_missing", stored["summary"])
        result = audit_run(run)
        self.assertTrue(result.get("ok"))

    def test_current_schema_is_at_least_two(self):
        self.assertGreaterEqual(LEDGER_SCHEMA, 2)


if __name__ == "__main__":
    unittest.main()
