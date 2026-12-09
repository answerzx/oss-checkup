import unittest
from datetime import datetime, timezone
import oss_checkup as oc


def fake_fetcher(responses):
    def f(path, token=None):
        for prefix, value in responses.items():
            if path.startswith(prefix):
                return value
        return None
    return f


class TestCheckup(unittest.TestCase):
    def test_perfect_repo(self):
        facts = {k: True for k, *_ in oc.CHECKS}
        points, results = oc.score(facts)
        self.assertEqual(points, 100)
        self.assertEqual(oc.grade(points), "A")
        self.assertTrue(all(r["tip"] is None for r in results))

    def test_empty_repo(self):
        points, results = oc.score({})
        self.assertEqual(points, 0)
        self.assertEqual(oc.grade(points), "F")
        self.assertEqual(len([r for r in results if r["tip"]]), len(oc.CHECKS))

    def test_weights_sum_to_100(self):
        self.assertEqual(sum(w for _, _, w, _ in oc.CHECKS), 100)

    def test_is_recent(self):
        now = datetime(2026, 12, 9, tzinfo=timezone.utc)
        self.assertTrue(oc.is_recent("2026-11-01T00:00:00Z", now=now))
        self.assertFalse(oc.is_recent("2026-01-01T00:00:00Z", now=now))
        self.assertFalse(oc.is_recent(None, now=now))

    def test_gather_with_fake_api(self):
        fetcher = fake_fetcher({
            "/repos/a/b/community": {"files": {"readme": {"url": "x"}, "contributing": None}},
            "/repos/a/b/issues": [{"number": 1}],
            "/repos/a/b": {"full_name": "a/b", "license": {"key": "mit"}, "description": "demo",
                           "topics": [], "pushed_at": "2000-01-01T00:00:00Z"},
        })
        facts = oc.gather("a/b", fetcher=fetcher)
        self.assertTrue(facts["readme"])
        self.assertTrue(facts["license"])
        self.assertFalse(facts["contributing"])
        self.assertTrue(facts["good_first_issues"])
        self.assertFalse(facts["recent_activity"])
        points, _ = oc.score(facts)
        self.assertEqual(points, 20 + 20 + 10 + 10)

    def test_render_contains_grade(self):
        points, results = oc.score({"readme": True})
        text = oc.render("a/b", points, results)
        self.assertIn("Score: 20/100", text)
        self.assertIn("Next steps", text)


if __name__ == "__main__":
    unittest.main()
