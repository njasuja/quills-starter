"""Offline checks. No credentials or network access required."""
import csv
import io
import runpy
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

skill = runpy.run_path(str(Path(__file__).resolve().parents[1] / "collect.py"))
base = ["--query", "sample", "--usd-per-post", "0.005", "--budget-usd", "0.05"]


class TestRecentSearch(unittest.TestCase):
    def test_failed_request_leaves_no_file(self):
        def fail(*args):
            raise ValueError("HTTP 429")

        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "sample.csv"
            with patch.dict(skill["main"].__globals__, fetch=fail), redirect_stdout(io.StringIO()):
                with self.assertRaisesRegex(ValueError, "429"):
                    skill["main"](base + ["--live", "--out", str(out)])
            self.assertFalse(out.exists())

    def test_plan_and_budget_never_connect(self):
        with patch("http.client.HTTPSConnection.connect") as connect:
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                skill["main"](base)
                with self.assertRaises(SystemExit):
                    skill["main"](base + ["--posts", "11", "--live", "--out", "unused.csv"])
                with self.assertRaises(SystemExit):
                    skill["main"](base + ["--budget-usd", "NaN", "--live"])
            connect.assert_not_called()

    def test_errors_and_count_mismatch(self):
        for response in [{"errors": [{}], "meta": {"result_count": 0}},
                         {"meta": {"result_count": 2}, "data": []}]:
            with self.assertRaises(ValueError):
                skill["convert"](response)
        self.assertEqual(skill["convert"]({"meta": {"result_count": 0}}), ([], False))

    def test_duplicate_and_reply(self):
        post = dict(id="2", text="short", note_tweet={"text": "full, text"},
                    created_at="2000-01-01T00:00:00Z", author_id="test-author",
                    conversation_id="1", referenced_tweets=[{"id": "1", "type": "replied_to"}])
        response = {"meta": {"result_count": 2, "next_token": "next"}, "data": [post, post]}
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "sample.csv"
            stdout = io.StringIO()
            with patch.dict(skill["main"].__globals__, fetch=lambda params: response):
                with redirect_stdout(stdout), redirect_stderr(io.StringIO()):
                    skill["main"](base + ["--live", "--out", str(out)])
                    with self.assertRaises(SystemExit):
                        skill["main"](base + ["--live", "--out", str(out)])
            self.assertIn("More pages signalled: True", stdout.getvalue())
            with out.open(encoding="utf-8", newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["text"], "full, text")
            self.assertEqual(rows[0]["parent"], "1")
            self.assertNotIn("test-author", out.read_text())


if __name__ == "__main__":
    unittest.main()
