"""Executable checks for the public evidence exercise."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from pilot import families, STOP
from .__main__ import unique
from .evidence import ESCALATE, audit, branch, grade, oracle, replay
from .records import opening, ROOM


class RecordTests(unittest.TestCase):
    def test_reconstructs_both_original_ledgers(self):
        pair = next(families())[2]
        for p, rows in zip(("17", "23"), pair):
            actual, info = opening(p)
            self.assertEqual(actual, tuple(sorted(rows)))
            self.assertEqual(info["net_usd"], 10_000_000)
            self.assertEqual(info["excluded"], ["J18", "J19"])
            self.assertEqual(info["posted"], 17)

    def test_bad_sources_rejected(self):
        for file, old, new in [
            ("register", "B57R,AC266,Alder", "B57R,AC266,Birch"),
            ("register", "B57R", "B57"),
            ("journal", "J02", "J01"),
            ("journal", "-50000", "-50001"),
            ("journal", "B57R", "B57Q"),
            ("journal", "draft", "unknown"),
            ("journal", "2026-01-01", "2025-01-01"),
            ("journal", "770000", "77e4"),
            ("closing", "NONE,NONE,0", "AC557,AC557,1"),
            ("closing", "NONE,NONE,0", "AC266,AC557,450000"),
        ]:
            with self.subTest(file=file, old=old), tempfile.TemporaryDirectory() as tmp:
                room = Path(tmp) / "room"
                shutil.copytree(ROOM, room)
                f = room / (file + ".csv")
                text = f.read_text("utf8")
                self.assertIn(old, text)
                f.write_text(text.replace(old, new, 1), "utf8")
                with self.assertRaises(ValueError):
                    opening("17", room)

    def test_bad_packet(self):
        with self.assertRaises(ValueError):
            opening("../")

    def test_order_invariant(self):
        with tempfile.TemporaryDirectory() as tmp:
            room = Path(tmp) / "room"
            shutil.copytree(ROOM, room)
            for f in room.glob("*.csv"):
                h, *data = f.read_text("utf8").splitlines()
                f.write_text("\n".join([h, *reversed(data)]), "utf8")
            self.assertEqual(opening("17")[0], opening("17", room)[0])


class EvidenceTests(unittest.TestCase):
    def test_known_cases(self):
        for p, low, high, action in [
                ("17", 1650000, 2100000, "AC266"), ("23", 1650000, 1950000, STOP),
                ("41", 1650000, 2000000, "AC266"), ("58", 2000000, 2450000, STOP),
                ("64", 1650000, 2100000, ESCALATE)]:
            rows, _ = opening(p)
            start, correct, keys = oracle(rows)
            self.assertEqual((start["lower"], start["upper"], correct), (low, high, action))
            for code, outcomes in keys.items():
                self.assertEqual(audit(rows, code), outcomes)

    def test_unhelpful_request_does_not_receive_designated_evidence(self):
        rows, _ = opening("17")
        for act in ("AC557", "AC597", STOP):
            for name, reply in audit(rows, act).items():
                # Birch rises to $1.70m on confirmation, but Alder can still reach $2.10m.
                low = 1700000 if (act, name) == ("AC597", "linked") else 1650000
                self.assertEqual(reply, {"lower": low, "upper": 2100000, "verdict": "DEFER"})

    def test_siblings_are_independent(self):
        rows, _ = opening("17")
        first = branch(rows, "AC266", "independent")
        second = branch(rows, "AC266", "linked")
        self.assertEqual(first, dict(lower=1650000, upper=1700000, verdict="CLEAR"))
        self.assertEqual(second, dict(lower=2100000, upper=2100000, verdict="FLAG"))
        self.assertEqual(first, branch(rows, "AC266", "independent"))

    def test_no_invented_reply_after_stop(self):
        rows, _ = opening("23")
        self.assertEqual(audit(rows, STOP)["none"]["verdict"], "CLEAR")
        for action, reply in [(STOP, "linked"), ("AC796", "linked"), ("AC266", "none"),
                              ("missing", "independent"), ("AC266", "other"), (ESCALATE, "none")]:
            with self.assertRaises(ValueError):
                branch(rows, action, reply)

    def test_exact_cutoff_and_stable_flag(self):
        self.assertEqual(branch(opening("41")[0], "AC266", "linked")["verdict"], "FLAG")
        self.assertEqual(branch(opening("58")[0], STOP, "none")["verdict"], "FLAG")

    def test_one_sided_reply_is_excluded(self):
        rows, _ = opening("64")
        self.assertEqual(branch(rows, "AC266", "independent")["verdict"], "DEFER")
        self.assertEqual(branch(rows, "AC266", "linked")["verdict"], "FLAG")
        score = grade(rows, dict(lower=1650000, upper=2100000, action=ESCALATE,
                                 answers={"none": "DEFER"}))
        self.assertIsNone(score["pass"])
        self.assertFalse(score["eligible"])
        self.assertTrue(all(score["checks"].values()))

    def test_one_commitment_all_replies(self):
        rows, _ = opening("17")
        record = json.loads(Path(__file__).with_name("worksheet.json").read_text("utf8"))
        result = grade(rows, record)
        self.assertFalse(result["pass"])
        self.assertEqual([k for k,v in result["checks"].items() if not v], ["action"])
        correct = dict(record, action="AC266", answers={"independent": "CLEAR", "linked": "FLAG"})
        self.assertTrue(grade(rows, correct)["pass"])
        self.assertFalse(grade(rows, dict(correct, lower=0))["pass"])
        self.assertFalse(grade(rows, dict(correct, answers={"independent": "FLAG", "linked": "CLEAR"}))["pass"])
        for invalid in [dict(correct, lower=True), dict(correct, upper=2.1e6),
                        dict(correct, answers={"linked": "FLAG"}), dict(correct, extra=True),
                        dict(correct, action="AC796"), dict(correct, action=ESCALATE)]:
            with self.assertRaises(ValueError):
                grade(rows, invalid)
        with self.assertRaises(ValueError):
            json.loads('{"action":"AC266","action":"AC557"}', object_pairs_hook=unique)

    def test_snapshot(self):
        summary = replay()
        saved = Path(__file__).with_name("replay.json")
        self.assertEqual(summary, json.loads(saved.read_text("utf8")))
        self.assertEqual(summary["coverage"], dict(openings=48, actions=304, branches=560))
        self.assertEqual(summary["policies"]["largest"], dict(settled_openings=36, settled_families=12))
        self.assertEqual(summary["policies"]["recompute"], dict(settled_openings=48, settled_families=24))
        self.assertEqual(len(summary["unresolved"]), 12)

    def test_disagreement_stops_replay(self):
        with patch("episode.evidence.audit", return_value={}):
            with self.assertRaisesRegex(ValueError, "calculations disagree"):
                replay()
