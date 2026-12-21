import json
from pathlib import Path
import subprocess
import sys
import unittest

from lab import analyze

ROOT = Path(__file__).resolve().parent


class Tests(unittest.TestCase):
    def test_cli_matches_documented_result(self):
        sample = subprocess.check_output(
            [sys.executable, str(ROOT / "lab.py"), str(ROOT / "examples/input.json")],
            text=True,
        )
        expected = json.loads((ROOT / "examples/expected.json").read_text())
        self.assertEqual(json.loads(sample), expected)

    def test_duplicate_snapshots_ignore_object_key_order(self):
        a = {"key": "x", "day": "2026-01-01", "state": {"a": 1, "b": 2}}
        b = {**a, "state": {"b": 2, "a": 1}}
        self.assertEqual(len(analyze({"observations": [a, b]})["history"]), 1)

    def test_conflicting_same_day_rejected(self):
        a = {"key": "x", "day": "2026-01-01", "state": {}}
        with self.assertRaisesRegex(ValueError, "conflicting"):
            analyze({"observations": [a, {**a, "state": None}]})

    def test_initial_deletion_does_not_create_history(self):
        self.assertEqual(analyze({"observations": [
            {"key": "x", "day": "2026-01-01", "state": None}]}), {"history": []})
