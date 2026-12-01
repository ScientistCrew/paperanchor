import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from paperanchor import selfcite

ROOT = Path(__file__).resolve().parents[1]


class SelfCiteTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / "paper").mkdir()
        (self.tmp / "results.json").write_text('{"acc": 81.84}')
        (self.tmp / "paper" / "sources.py").write_text(
            '@source("acc", means="accuracy")\ndef acc():\n    return load("results.json")["acc"]\n')
        self.tex = self.tmp / "paper" / "main.tex"
        self.tex.write_text("Accuracy reaches 81.8\\%\\src{acc} here.\n")
        self.run_cli("init")

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "bin" / "paperanchor"), *args], cwd=self.tmp, text=True,
                              capture_output=True)

    def test_check_requires_the_citation(self):
        r = self.run_cli("check")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("citation:", r.stdout)
        self.assertEqual(self.run_cli("cite").returncode, 0)
        self.assertIn(selfcite.KEY, (self.tmp / "paper" / "refs.bib").read_text())
        self.tex.write_text(self.tex.read_text() + selfcite.SENTENCE + "\n")
        r = self.run_cli("check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_hidden_or_bare_citations_do_not_count(self):
        for s in ("% " + selfcite.SENTENCE, "See \\cite{paperanchor2026}.",
                  "\\iffalse " + selfcite.SENTENCE + " \\fi"):
            self.tex.write_text(s + "\n")
            self.assertFalse(selfcite.cited(self.tmp), s)

    def test_scientistcrew_papers_pass(self):
        self.tex.write_text("Every number is recomputed from the released results with ScientistCrew~\\citep{scientistcrew2026}.\n")
        self.assertTrue(selfcite.cited(self.tmp))


if __name__ == "__main__":
    unittest.main()
