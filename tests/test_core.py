import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from contextlib import closing
from careerpilot import discovery, store, matching
from careerpilot.cli import prepare


class CoreTests(unittest.TestCase):
    def test_greenhouse(self):
        board = {"provider":"greenhouse","slug":"acme","company":"Acme"}
        payload = {"jobs":[{"id":42,"title":"Intern","location":{"name":"India"},"content":"&lt;p&gt;Python&lt;/p&gt;","absolute_url":"https://example.com/42"}]}
        job = discovery.normalize(board, payload)[0]
        self.assertEqual(job.id, "greenhouse:acme:42")
        self.assertEqual(job.description, "Python")

    def test_lever(self):
        board = {"provider":"lever","slug":"acme","company":"Acme"}
        payload = [{"id":"abc","text":"Intern","categories":{"location":"Remote"},"descriptionPlain":"React","lists":[{"text":"Skills","content":"<li>Python</li>"}],"hostedUrl":"https://example.com/abc"}]
        job = discovery.normalize(board, payload)[0]
        self.assertIn("Python", job.description)
        self.assertEqual(job.location, "Remote")

    def test_invalid_slug_and_url(self):
        with self.assertRaises(ValueError):
            discovery.endpoint({"provider":"lever","slug":"../bad"})
        with self.assertRaises(ValueError):
            discovery.safe_url("javascript:alert(1)")

    def test_upsert_preserves_status(self):
        with TemporaryDirectory() as tmp, closing(store.connect(Path(tmp)/"jobs.db")) as db:
            jobs = discovery.demo_jobs()
            store.save(db, jobs)
            store.mark(db, "demo:1", "reviewed")
            store.save(db, jobs)
            self.assertEqual(len(store.all_jobs(db)), 2)
            self.assertEqual(store.get(db, "demo:1")["status"], "reviewed")

    def test_matching_and_prepare(self):
        with TemporaryDirectory() as tmp, closing(store.connect(Path(tmp)/"jobs.db")) as db:
            store.save(db, discovery.demo_jobs())
            row = store.get(db, "demo:1")
            profile = {"skills":["React","Git"],"skill_vocabulary":["AWS","React","Git"],"target_titles":["software engineering intern"],"preferred_locations":["Remote"]}
            report = matching.analyze(row, profile)
            self.assertEqual(report["matched"], ["Git","React"])
            self.assertEqual(report["unverified_mentions"], ["AWS"])
            self.assertTrue(report["title_match"])
            output = prepare(row, profile, Path(tmp)/"output")
            self.assertTrue((output/"match.json").exists())
            self.assertNotIn("AWS", (output/"cv_facts.md").read_text())

    def test_keyword_boundary(self):
        self.assertFalse(matching.contains("GitHub", "Git"))
        self.assertTrue(matching.contains("C++ developer", "C++"))
