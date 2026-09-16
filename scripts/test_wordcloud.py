"""Check the real images and guard the original research copy/layout."""
import unittest
from pathlib import Path

import yaml
from PIL import Image
from build_wordcloud import corpus, fingerprint

ROOT = Path(__file__).resolve().parents[1]


class WordcloudImageTests(unittest.TestCase):
    def test_images_match_current_corpus(self):
        manifest = yaml.safe_load((ROOT / "_data/research_wordcloud.yml").read_text())
        self.assertEqual(manifest["corpus_hash"], fingerprint(corpus()))
        self.assertEqual(manifest["publications"], len(corpus()))
        for variant, file in [("desktop", "research-wordcloud.png"),
                              ("mobile", "research-wordcloud-mobile.png")]:
            meta = manifest[variant]
            with Image.open(ROOT / "images" / file) as image:
                self.assertEqual(image.size, (meta["width"], meta["height"]))
                self.assertEqual(meta["words"], 60)
                # The original summary must never be covered by generated text.
                self.assertIsNone(image.getchannel("A").crop(meta["reserved"]).getbbox())
                self.assertIsNotNone(image.getchannel("A").getbbox())

    def test_no_new_visible_wordcloud_ui(self):
        template = (ROOT / "_includes/research-map.html").read_text(encoding="utf-8")
        self.assertIn("<img ", template)
        self.assertIn("<picture ", template)
        for unwanted in ("<figure", "<script", "Research in words", "<details", "figcaption",
                         "论文中的研究关键词", "research-wordcloud__status"):
            self.assertNotIn(unwanted, template)
        for original in ("{{ map.core_title }}", "{{ map.outcome }}",
                         "research-constellation__header", "research-constellation__core",
                         "research-constellation__legend"):
            self.assertIn(original, template)
        data = yaml.safe_load((ROOT / "_data/research_map.yml").read_text(encoding="utf-8"))
        self.assertEqual(data["en"]["core_title"], "Human-like Agents")
        self.assertEqual(data["zh"]["core_title"], "拟人化智能体")


if __name__ == "__main__":
    unittest.main()
