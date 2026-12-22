import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core import evaluate_entry, summarize_trial  # noqa: E402

TRIAL = {"start_date": "2026-01-01", "review_date": "2026-01-08"}


def entry(**kw):
    base = {"name": "example-contest", "entry_fee": 0,
            "requires_social_post": False, "requires_recruiting": False,
            "date": "2026-01-03"}
    base.update(kw)
    return base


class EvaluateEntryTests(unittest.TestCase):
    def test_free_entry_allowed(self):
        self.assertEqual(evaluate_entry(entry(), TRIAL)["verdict"], "allowed_free")

    def test_paid_entry_blocked(self):
        self.assertEqual(evaluate_entry(entry(entry_fee=5), TRIAL)["verdict"],
                         "blocked_paid_entry")

    def test_social_post_blocked(self):
        self.assertEqual(evaluate_entry(entry(requires_social_post=True), TRIAL)["verdict"],
                         "blocked_social_post")

    def test_recruiting_blocked(self):
        self.assertEqual(evaluate_entry(entry(requires_recruiting=True), TRIAL)["verdict"],
                         "blocked_recruiting")

    def test_before_window(self):
        self.assertEqual(evaluate_entry(entry(date="2025-12-31"), TRIAL)["verdict"],
                         "outside_trial_window")

    def test_after_window(self):
        self.assertEqual(evaluate_entry(entry(date="2026-01-09"), TRIAL)["verdict"],
                         "outside_trial_window")

    def test_paid_beats_social(self):
        ev = evaluate_entry(entry(entry_fee=1, requires_social_post=True), TRIAL)
        self.assertEqual(ev["verdict"], "blocked_paid_entry")

    def test_boundary_dates_allowed(self):
        self.assertEqual(evaluate_entry(entry(date="2026-01-01"), TRIAL)["verdict"],
                         "allowed_free")
        self.assertEqual(evaluate_entry(entry(date="2026-01-08"), TRIAL)["verdict"],
                         "allowed_free")


class SummarizeTests(unittest.TestCase):
    def test_silent_when_no_profit(self):
        r = summarize_trial([entry()], TRIAL, "2026-01-03", 0)
        self.assertEqual(r["reporting"], "silent_until_review")
        self.assertEqual(r["review"], "in_trial")
        self.assertEqual(r["recommendation"], "keep_running")

    def test_report_now_when_profit(self):
        r = summarize_trial([entry()], TRIAL, "2026-01-03", 12.5)
        self.assertEqual(r["reporting"], "report_now")

    def test_review_due_drop_without_profit(self):
        r = summarize_trial([entry()], TRIAL, "2026-01-08", 0)
        self.assertEqual(r["review"], "decision_due")
        self.assertEqual(r["recommendation"], "drop_candidate")

    def test_review_due_keep_with_profit(self):
        r = summarize_trial([entry()], TRIAL, "2026-01-09", 3)
        self.assertEqual(r["recommendation"], "keep_candidate")

    def test_counts_and_blocked(self):
        r = summarize_trial([entry(), entry(entry_fee=2), entry(date="2026-02-01")],
                            TRIAL, "2026-01-03", 0)
        self.assertEqual(r["allowed"], 1)
        self.assertEqual(r["blocked"], 1)
        self.assertEqual(r["counts"]["outside_trial_window"], 1)


class CliTests(unittest.TestCase):
    def run_cli(self, payload):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(payload, f)
            path = f.name
        return subprocess.run([sys.executable, str(ROOT / "src" / "cli.py"), path],
                              capture_output=True, text=True)

    def test_cli_ok_exit_0(self):
        p = self.run_cli({"entries": [entry()], "trial": TRIAL,
                          "today": "2026-01-03", "profit": 0})
        self.assertEqual(p.returncode, 0)
        self.assertEqual(json.loads(p.stdout)["allowed"], 1)

    def test_cli_blocked_exit_2(self):
        p = self.run_cli({"entries": [entry(entry_fee=9)], "trial": TRIAL,
                          "today": "2026-01-03", "profit": 0})
        self.assertEqual(p.returncode, 2)


if __name__ == "__main__":
    unittest.main()
