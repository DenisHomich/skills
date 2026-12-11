import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from feature_queue import frontier


def ticket(ref, blockers=(), status="pending"):
    return {"ref": ref, "blocked_by": list(blockers), "status": status}


class QueueTests(unittest.TestCase):
    def test_dependencies_override_listing_and_review_does_not_unlock(self):
        state = {"tickets": [ticket("b", ["a"]), ticket("a")]}
        self.assertEqual(frontier(state)["next"], "a")
        state["tickets"][1]["status"] = "reviewed"
        result = frontier(state)
        self.assertIsNone(result["next"])
        self.assertEqual(result["waiting_on"], {"b": ["a"]})
        state["tickets"][1]["status"] = "published"
        self.assertEqual(frontier(state)["next"], "b")

    def test_active_or_unpublished_checkpoint_prevents_second_writer(self):
        for status in ("running", "paused", "reviewed"):
            with self.subTest(status=status):
                result = frontier({"tickets": [ticket("a", status=status), ticket("b")]})
                self.assertEqual(result["ready"], ["b"])
                self.assertIsNone(result["next"])

    def test_external_prerequisite_needs_observed_satisfaction(self):
        state = {"tickets": [ticket("a", ["other/repo#2"])], "external": [
            {"ref": "other/repo#2", "satisfied": False, "evidence": "API unavailable"}]}
        self.assertEqual(frontier(state)["waiting_on"], {"a": ["other/repo#2"]})
        state["external"][0].update(satisfied=True, evidence="API integration check passed")
        self.assertEqual(frontier(state)["next"], "a")

    def test_cycle_rejected_even_if_tickets_claim_published(self):
        with self.assertRaisesRegex(ValueError, "cycle"):
            frontier({"tickets": [ticket("a", ["b"], "published"), ticket("b", ["a"], "published")]})

    def test_unknown_blocker_is_not_silently_ready(self):
        with self.assertRaisesRegex(ValueError, "unrecorded blockers"):
            frontier({"tickets": [ticket("a", ["missing"])]})

    def test_equal_priority_follows_snapshot_order(self):
        result = frontier({"tickets": [ticket("c"), ticket("a"), ticket("b")]})
        self.assertEqual(result["ready"], ["c", "a", "b"])
        self.assertEqual(result["next"], "c")

    def test_only_evidenced_completion_statuses_complete_graph(self):
        self.assertTrue(frontier({"tickets": [ticket("a", status="published"),
                                             ticket("b", ["a"], "satisfied")]})["complete"])
        self.assertFalse(frontier({"tickets": [ticket("a", status="blocked")]})["complete"])
        with self.assertRaisesRegex(ValueError, "invalid status"):
            frontier({"tickets": [ticket("a", status="closed")]})

    def test_malformed_snapshots_fail_closed(self):
        invalid = [None, {"tickets": []}, {"tickets": [ticket("a"), ticket("a")]},
                   {"tickets": [ticket("a", ["a", "a"])]},
                   {"tickets": [ticket("a", status=[])]},
                   {"tickets": [ticket("a")], "external": [
                       {"ref": "b", "satisfied": "false", "evidence": "blocked"}]},
                   {"tickets": [ticket("a")], "external": [
                       {"ref": "b", "satisfied": True, "evidence": ""}]}]
        for state in invalid:
            with self.subTest(state=state), self.assertRaises(ValueError):
                frontier(state)

    def test_cli_is_read_only_and_reports_invalid_input(self):
        script = Path(__file__).with_name("feature_queue.py")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "state.json"
            original = json.dumps({"tickets": [ticket("a")]})
            path.write_text(original)
            command = [sys.executable, "-B", str(script), str(path)]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["next"], "a")
            self.assertEqual(path.read_text(), original)
            path.write_text("{invalid")
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("error", json.loads(result.stderr))


if __name__ == "__main__":
    unittest.main()
