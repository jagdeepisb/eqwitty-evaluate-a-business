"""The one-page reader view is additional to the complete evidence review."""
import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "analysis-kit"))
from conformance import renderer
from to_report import convert


class DecisionPage(unittest.TestCase):
    def setUp(self):
        self.kit = renderer()
        self.report = convert(json.loads((ROOT / "benchmarks/research-early-saas-v1.4.json").read_bytes()),
                              "1"*64, report_version="1.3")

    def test_project_whole_findings_without_mutating_report(self):
        original = copy.deepcopy(self.report)
        page = self.kit.decision_page(self.report)
        self.assertIn("Withhold a valuation range.", page)
        self.assertIn("USD 100,000", page)
        self.assertIn("Web research and outreach were unavailable.", page)
        self.assertIn(self.report["missing_information"][0]["item"], page)
        self.assertNotIn('href="#', page)
        self.assertEqual(original, self.report)
        self.assertTrue(self.kit.pdf_bytes(self.report, decision=True).startswith(b"%PDF-"))

    def test_overflow_rejected_instead_of_hidden(self):
        self.report["objective"] = "A very long finding. " * 300
        with self.assertRaisesRegex(ValueError, "exceeds one page"):
            self.kit.pdf_bytes(self.report, decision=True)

    def test_prompt_contract(self):
        prompt = (ROOT / "prompts/evaluate.md").read_text()
        self.assertTrue(prompt.startswith("Evaluate the company "))
        self.assertNotRegex(prompt, "[#*]")
        for term in ("standalone mode", "exact source commit", "published stable", "one-page",
                     "bottom-up", "paying customers", "downside", "threshold"):
            self.assertIn(term, prompt)
