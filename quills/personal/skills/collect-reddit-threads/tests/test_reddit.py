"""Offline checks. No credentials or network access required."""
import csv
import io
import runpy
import tempfile
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

skill = runpy.run_path(str(Path(__file__).resolve().parents[1] / "collect.py"))
base = ["--community", "sample", "--query", "sample"]


def listing(*items):
    return {"kind": "Listing", "data": {"children": list(items)}}


def entry(kind, name, **extra):
    return {"kind": kind, "data": dict(name=name, author="test-author", permalink="/",
                                      created_utc=time.time() - 60, **extra)}


class TestThreadSample(unittest.TestCase):
    def test_failed_request_leaves_no_file(self):
        def fail(*args):
            raise ValueError("HTTP 429")

        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "sample.csv"
            with patch.dict(skill["main"].__globals__, fetch=fail), redirect_stdout(io.StringIO()):
                with self.assertRaisesRegex(ValueError, "429"):
                    skill["main"](base + ["--live", "--out", str(out)])
            self.assertFalse(out.exists())

    def test_plan_never_connects(self):
        with patch("http.client.HTTPSConnection.connect") as connect:
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                skill["main"](base)
                with self.assertRaises(SystemExit):
                    skill["main"](base + ["--threads", "11", "--live"])
            connect.assert_not_called()

    def test_context_and_gap_handling(self):
        link = entry("t3", "t3_a", title="Title", selftext="Opening")
        reply = entry("t1", "t1_c", parent_id="t1_b", body="Reply")
        comment = entry("t1", "t1_b", parent_id="t3_a", body="Body", replies=listing(reply))
        page = [listing(link), listing(comment, reply, {"kind": "more"})]
        rows, gaps = skill["format_thread"](page, "t3_a", {})
        self.assertEqual((len(rows), gaps), (3, 1))
        self.assertEqual(rows[-1][5:7], ["t1_b", "Reply"])
        self.assertIn("Parent: Body", rows[-1][-1])
        comment["data"]["body"] = "[deleted]"
        rows, gaps = skill["format_thread"](page, "t3_a", {})
        self.assertIn("[unavailable]", rows[1][-1])
        self.assertNotIn("[deleted]", str(rows))
        self.assertGreater(gaps, 1)

    def test_duplicate_hits_and_stale_threads(self):
        link = entry("t3", "t3_a", id="a", title="Title", selftext="Opening")
        old = entry("t3", "t3_b", id="b")
        old["data"]["created_utc"] = 0
        pages = iter([listing(old, link, link), [listing(link), listing()]])
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "sample.csv"
            with patch.dict(skill["main"].__globals__, fetch=lambda *args: next(pages)):
                with patch("time.sleep"), redirect_stdout(io.StringIO()):
                    skill["main"](base + ["--live", "--out", str(out)])
            with out.open(encoding="utf-8", newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual([r["id"] for r in rows], ["t3_a"])
            self.assertNotIn("test-author", out.read_text())


if __name__ == "__main__":
    unittest.main()
