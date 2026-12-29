"""Additional repository checks for the two-file experiment."""
import json
from pathlib import Path
import unittest

from pilot import exhaustive, families
from transfer import check, combine, files

ROOT = Path(__file__).resolve().parent


class FileTransfer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sales = (ROOT / "sample/sales.csv").read_text("utf8")
        cls.links = (ROOT / "sample/ownership.csv").read_text("utf8")

    def test_report_matches_saved_results(self):
        report = json.loads(json.dumps(check()))
        self.assertEqual(report, json.loads((ROOT / "transfer-results.json").read_text("utf8")))
        self.assertEqual(len(report["details"]), 48)
        self.assertEqual(report["counts"], dict(exact_id_recoveries=48, rejected_bad_files=96,
                         unchanged_totals=48, different_request=14, other_key_change=3,
                         no_single_question=31))
        for item in report["details"]:
            self.assertEqual(item["total"], 10_000_000)
            if item["category"] == "other_key_change":
                before, after = item["correct"], item["positional"]
                self.assertEqual(before[0][2], after[0][2])
                self.assertEqual(before[1], after[1])
                self.assertNotEqual(before[0][:2], after[0][:2])

    def test_published_sample_and_both_questions(self):
        original = next(families())[2][0]
        self.assertEqual(files(original), (self.sales, self.links))
        rows = combine(self.sales, self.links)
        wrong = combine(self.sales, self.links, broken=True)
        self.assertEqual(rows, original)
        self.assertEqual(exhaustive(rows), ((1_650_000, 2_100_000, "AC266"), ("CLEAR", "FLAG")))
        self.assertEqual(exhaustive(wrong)[0][2], "AC796")
        self.assertIn(("AC796", 780_000, "Firm1", False), rows)

    def test_all_rotations_preserve_every_record(self):
        for _, _, packets in families():
            for rows in packets:
                sales, links = files(rows)
                header, *data = links.splitlines()
                for n in range(len(data)):
                    rotated = "\n".join([header] + data[n:] + data[:n])
                    self.assertEqual(combine(sales, rotated), rows)

    def test_unmatched_or_duplicate_sales(self):
        for bad in [self.sales.replace("AC266", "OTHER"), self.sales + "AC266,450000\n"]:
            with self.assertRaises(ValueError):
                combine(bad, self.links)

    def test_unknown_link_status_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unknown status"):
            combine(self.sales, self.links.replace(",open,", ",unclear,", 1))

    def test_wrong_header_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unexpected columns"):
            combine(self.sales.replace("sales_usd", "sales_cents"), self.links)


if __name__ == "__main__":
    unittest.main(verbosity=2)
