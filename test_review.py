import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from review import review


HERE = Path(__file__).resolve().parent


class AccessReviewTests(unittest.TestCase):
    def test_sample_cli_matches_report(self):
        result = subprocess.run(
            [sys.executable, str(HERE / "review.py"), str(HERE / "sample.json")],
            check=True, capture_output=True, text=True,
        )
        report = (HERE / "SAMPLE-REPORT.md").read_text()
        self.assertEqual(result.stdout, report.split("```text\n")[1].split("```")[0])
        self.assertEqual(result.stderr, "")

    def test_active_named_account_is_not_flagged(self):
        self.assertEqual(review({
            "staff": [{"id": "a", "status": "active"}],
            "accounts": [{"service": "Bookings", "login": "a", "kind": "named", "owner": "a"}],
        }), [])

    def test_shared_account_owned_by_departed_member_needs_new_owner(self):
        found = review({
            "staff": [{"id": "a", "status": "left"}],
            "accounts": [{"service": "Bookings", "login": "frontdesk", "kind": "shared", "owner": "a"}],
        })
        self.assertEqual([row[0] for row in found], ["REPLACE", "ASSIGN"])

    def test_duplicate_account_refused(self):
        data = json.loads((HERE / "sample.json").read_text())
        data["accounts"].append({**data["accounts"][0], "login": "MORGAN"})
        with self.assertRaisesRegex(ValueError, "duplicate account"):
            review(data)

    def test_invalid_json_cli_fails_without_partial_report(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.json"
            path.write_text("{", encoding="utf-8")
            result = subprocess.run([sys.executable, str(HERE / "review.py"), str(path)],
                                    capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("Cannot review inventory", result.stderr)


if __name__ == "__main__":
    unittest.main()
