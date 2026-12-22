"""Check word filtering, image weight and the simple word-cloud layout."""
import hashlib
import unittest
from pathlib import Path

import yaml
from PIL import Image
from build_wordcloud import corpus, local_source, fingerprint, frequencies, select_terms, MIN_FREQUENCY, MAX_WORDS

ROOT = Path(__file__).resolve().parents[1]


class WordcloudImageTests(unittest.TestCase):
    def test_images_match_current_corpus(self):
        manifest = yaml.safe_load((ROOT / "_data/research_wordcloud.yml").read_text())
        if local_source() is None:
            self.skipTest("Full corpus is only available on the maintainer's machine")
        papers = corpus()
        self.assertEqual(manifest["corpus_hash"], fingerprint(papers))
        self.assertEqual(manifest["publications"], len(papers))
        self.assertEqual(manifest["abstracts"], sum(bool(p["abstract"]) for p in papers))
        self.assertEqual(manifest["terms"], select_terms(frequencies(papers)))

    def test_public_images(self):
        manifest = yaml.safe_load((ROOT / "_data/research_wordcloud.yml").read_text())
        self.assertTrue(all(t["count"] >= MIN_FREQUENCY for t in manifest["terms"]))
        self.assertLessEqual(len(manifest["terms"]), MAX_WORDS)
        image_paths = [ROOT / "images/research-wordcloud.png", ROOT / "images/research-wordcloud-mobile.png"]
        self.assertEqual(manifest["asset_hash"], hashlib.sha256(
            b"".join(p.read_bytes() for p in image_paths)).hexdigest()[:16])
        for variant, file in [("desktop", "research-wordcloud.png"),
                              ("mobile", "research-wordcloud-mobile.png")]:
            meta = manifest[variant]
            with Image.open(ROOT / "images" / file) as image:
                self.assertEqual(image.size, (meta["width"], meta["height"]))
                self.assertEqual(meta["words"], len(manifest["terms"]))
                self.assertGreaterEqual(meta["max_font_size"] / meta["min_font_size"], 4)
                self.assertEqual(image.mode, "P")
                self.assertLess((ROOT / "images" / file).stat().st_size, 45000)
                self.assertGreater(len(image.getcolors()), 10)

    def test_no_new_visible_wordcloud_ui(self):
        template = (ROOT / "_includes/research-map.html").read_text(encoding="utf-8")
        self.assertIn("<img ", template)
        self.assertIn("<picture ", template)
        for unwanted in ("<figure", "<script", "Research in words", "<details", "figcaption",
                         "论文中的研究关键词", "research-wordcloud__status",
                         "research-constellation__core", "research-constellation__legend",
                         "source_note", "{{ map.outcome }}", "Auto-built", "Role & persona"):
            self.assertNotIn(unwanted, template)
        for original in ("{{ map.core_title }}", "research-constellation__header"):
            self.assertIn(original, template)
        data = yaml.safe_load((ROOT / "_data/research_map.yml").read_text(encoding="utf-8"))
        self.assertEqual(data["en"]["core_title"], "Human-like Agents")
        self.assertEqual(data["zh"]["core_title"], "拟人化智能体")

    def test_frequency_threshold(self):
        self.assertEqual(select_terms([{"term": "test", "count": MIN_FREQUENCY-1}]), [])
        self.assertEqual(len(select_terms([{"term": "test", "count": MIN_FREQUENCY}])), 1)


if __name__ == "__main__":
    unittest.main()
