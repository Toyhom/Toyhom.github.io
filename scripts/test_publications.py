"""Offline checks for homepage data. Run with the same requirements as refresh_publications.py."""
import unittest
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]


class HomepageDataTests(unittest.TestCase):
    def test_publications(self):
        papers = yaml.safe_load((ROOT / "_data/publications.yml").read_text(encoding="utf-8"))
        self.assertTrue(papers)
        self.assertEqual(len(papers), len({p["title"].lower() for p in papers}))
        for paper in papers:
            with self.subTest(title=paper["title"]):
                for field in ("title", "authors", "venue", "abstract", "abstract_source", "abstract_verified"):
                    self.assertTrue(paper.get(field), field)
                self.assertIn(paper["category"], ("representative", "other", "preprint"))
                self.assertEqual(paper["abstract_status"], "verified")
                self.assertGreater(len(paper["abstract"].split()), 60)
                self.assertTrue(any(link["label"] == "Paper" for link in paper["links"]))
        self.assertEqual(len(papers), len({p["abstract_source"] for p in papers}))

    def test_contributions(self):
        entries = yaml.safe_load((ROOT / "_data/research_contributions.yml").read_text(encoding="utf-8"))
        self.assertEqual(len(entries), len({e["id"] for e in entries}))
        for entry in entries:
            for lang in ("en", "zh"):
                self.assertTrue(entry[lang]["title"])
                self.assertTrue(entry.get("venues") or entry[lang]["description"])
        for page, lang in (("about", "en"), ("chinese", "zh")):
            text = (ROOT / f"_pages/{page}.md").read_text(encoding="utf-8")
            self.assertIn(f'research-contributions.html lang="{lang}"', text)
            self.assertIn(f'research-map.html lang="{lang}"', text)
            self.assertNotIn("Chinese-medical-dialogue-data", text)


if __name__ == "__main__":
    unittest.main()
