"""report.html: escaping, safe links, provenance, demo output."""

import re
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch

from mycelia.blackboard import Artifact, Blackboard, Provenance
from mycelia.config import Config
from mycelia.htmlreport import render_html, safe_url, source_links
from mycelia.loop import Harness


class Anchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.hrefs.append(dict(attrs))


class LinkTests(unittest.TestCase):
    def url(self, source, tool=""):
        links = source_links(source, tool)
        self.assertEqual(len(links), 1, links)
        return links[0][1]

    def test_identifier_types(self):
        cases = [
            ("PMID: 12345678", "", "https://pubmed.ncbi.nlm.nih.gov/12345678/"),
            ("12345678", "pubmed_search", "https://pubmed.ncbi.nlm.nih.gov/12345678/"),
            ("PMC1234567", "", "https://europepmc.org/article/PMC/PMC1234567"),
            ("epmc:99887766", "", "https://europepmc.org/article/MED/99887766"),
            ("CHEMBL25", "chembl_compound", "https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL25/"),
            ("chembl:CHEMBL203", "chembl_target", "https://www.ebi.ac.uk/chembl/target_report_card/CHEMBL203/"),
            ("P00533", "", "https://www.uniprot.org/uniprotkb/P00533"),
            ("uniprot:Q9Y6K9", "", "https://www.uniprot.org/uniprotkb/Q9Y6K9"),
            ("pdb:1ABC", "", "https://www.rcsb.org/structure/1ABC"),
            ("4hhb", "pdb_lookup", "https://www.rcsb.org/structure/4HHB"),
            ("NCT01234567", "", "https://clinicaltrials.gov/study/NCT01234567"),
            ("doi:10.1038/s41586-020-2649-2", "", "https://doi.org/10.1038/s41586-020-2649-2"),
            ("10.1000/xyz(123)", "", "https://doi.org/10.1000/xyz(123)"),
            ("CID: 2244", "", "https://pubchem.ncbi.nlm.nih.gov/compound/2244"),
            ("2244", "pubchem_compound", "https://pubchem.ncbi.nlm.nih.gov/compound/2244"),
            ("ENSG00000146648", "", "https://platform.opentargets.org/target/ENSG00000146648"),
            ("EFO_0000616", "", "https://platform.opentargets.org/disease/EFO_0000616"),
            ("AF-P00533-F1", "", "https://alphafold.ebi.ac.uk/entry/P00533"),
            ("biorxiv:10.1101/2020.01.01.123456", "",
             "https://www.biorxiv.org/content/10.1101/2020.01.01.123456"),
            ("https://example.org/a?b=1", "", "https://example.org/a?b=1"),
        ]
        for source, tool, want in cases:
            with self.subTest(source=source):
                self.assertEqual(self.url(source, tool), want)

    def test_unsafe_or_unknown_sources_are_not_linked(self):
        for source in ["javascript:alert(1)", "JaVaScRiPt:alert(1)", "data:text/html,<script>",
                       "file:///etc/passwd", "vbscript:x", "ftp://x.org/a", "//evil.org",
                       "http://", "https://a b.org", "https://x.org/\x00", "7", "random words",
                       "doi:not-a-doi", "pmid:abc", "pdb:toolong", ""]:
            with self.subTest(source=source):
                self.assertEqual(source_links(source), [])
        self.assertIsNone(safe_url("javascript:alert(1)"))
        self.assertEqual(safe_url(" HTTPS://Example.org "), "HTTPS://Example.org")

    def test_bare_numbers_need_tool_hint(self):
        self.assertEqual(source_links("12345678"), [])
        self.assertEqual(source_links("12345678", "chembl_compound"), [])


class RenderTests(unittest.TestCase):
    def tmpdir(self):
        # Registered before bb.close, so cleanups (LIFO) close the log first:
        # Windows cannot delete a file that is still open.
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return tmp.name

    def board(self, tmp):
        bb = Blackboard("Goal <b>x</b>", Path(tmp))
        self.addCleanup(bb.close)
        return bb

    def art(self, bb, verdict, source, title="T", tool="pubmed_search"):
        a = Artifact("finding", title, {"summary": "S"},
                     Provenance(agent="lit", tool=tool, params={"q": "x"}, source=source,
                                result_hash="h"))
        bb.add(a)
        bb.set_verdict(a.id, verdict, "because", 0.7)
        return a

    def test_escapes_everything(self):
        evil = "<script>alert(1)</script>"
        tmp = self.tmpdir()
        bb = self.board(tmp)
        bb.goal = f"G {evil}"
        a = Artifact("finding", f"title {evil}",
                     {"summary": f"abstract {evil}", "k": evil, "claimed_confidence": evil},
                     Provenance(agent=evil, tool=f"t{evil}", params={"p": evil},
                                source="javascript:alert(1)", note=evil, result_hash=evil))
        bb.add(a)
        bb.set_verdict(a.id, "admit", f"why {evil}", 0.5)
        bb.add(Artifact("candidate", "c", {"name": evil, "smiles": evil}, Provenance(agent="x")))
        bb.skills.append({"name": evil, "condition": evil, "action": evil})
        doc = render_html(bb, "mock", {"spent_usd": 0, "calls": 0}, f"r {evil}")
        self.assertNotIn("<script", doc.lower())
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", doc)
        p = Anchors()
        p.feed(doc)
        # The only anchor is the trusted relative link to the companion dossier.
        self.assertEqual([h["href"] for h in p.hrefs], ["dossier.html"])

    def test_attribute_injection_in_url(self):
        tmp = self.tmpdir()
        bb = self.board(tmp)
        self.art(bb, "admit", 'https://x.org/a"onmouseover="alert(1)')
        p = Anchors()
        p.feed(render_html(bb, ""))
        source_links_found = [h for h in p.hrefs if h.get("href") != "dossier.html"]
        self.assertEqual(len(source_links_found), 1)
        self.assertNotIn("onmouseover", source_links_found[0])
        self.assertEqual(source_links_found[0]["rel"], "noopener noreferrer")

    def test_decisions_provenance_and_links(self):
        tmp = self.tmpdir()
        bb = self.board(tmp)
        self.art(bb, "admit", "PMID: 123", title="Alpha")
        self.art(bb, "defer", "NCT01234567", title="Beta")
        self.art(bb, "reject", "https://example.org/r", title="Gamma")
        bb.add(Artifact("finding", "Delta", {"summary": "s"}, Provenance(agent="x")))
        doc = render_html(bb, "mock", {"spent_usd": 0.01, "calls": 2}, "done")
        for want in ("Alpha", "Beta", "Gamma", "Delta", "because", "0.70", "pubmed_search",
                     "https://pubmed.ncbi.nlm.nih.gov/123/",
                     "https://clinicaltrials.gov/study/NCT01234567", "https://example.org/r",
                     "badge admit", "badge defer", "badge reject", "badge pending",
                     "prefers-color-scheme:dark", "Simulation", "Caveats", "ungrounded",
                     "not reviewed"):
            self.assertIn(want, doc)
        self.assertNotRegex(doc, r"<script|<link|<img|src=")
        self.assertIn('rel="noopener noreferrer"', doc)
        self.assertNotIn("Simulation", render_html(bb, "deepseek"))


class DemoFileTests(unittest.TestCase):
    @patch("mycelia.llm.time.sleep")
    def test_demo_writes_html(self, _):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        h = Harness("Review sample records",
                    Config(run_dir=Path(tmp.name), demo=True, max_cycles=2))
        self.addCleanup(h.bb.close)
        h.start()
        h.join(10)
        html = (h.run_dir / "report.html").read_text(encoding="utf-8")
        self.assertTrue(html.startswith("<!DOCTYPE html>"))
        self.assertIn("Simulation", html)
        self.assertIn("Admitted findings", html)
        self.assertIn("cycle limit reached", html)
        self.assertFalse(list(h.run_dir.glob("*.tmp")))
        self.assertIsNotNone(re.search(r"badge (admit|defer|reject)", html))


if __name__ == "__main__":
    unittest.main()
