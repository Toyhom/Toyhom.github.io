"""Check that all head/manifest favicon references resolve to real assets."""
import json
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


class FaviconTests(unittest.TestCase):
    def test_shared_head_assets(self):
        head = (ROOT / "_includes/head/custom.html").read_text(encoding="utf-8")
        for asset in re.findall(r"'(/(?:images/[^']+|favicon\.ico))'", head):
            self.assertTrue((ROOT / asset.lstrip("/")).is_file(), asset)
        self.assertNotIn("M44lzPylqQ", head)
        self.assertIn('include head/custom.html', (ROOT / "_layouts/default.html").read_text())

    def test_manifest(self):
        manifest = json.loads((ROOT / "images/manifest.json").read_text(encoding="utf-8"))
        self.assertIn("Yihong Tang", manifest["name"])
        for icon in manifest["icons"]:
            with Image.open(ROOT / "images" / icon["src"].split("?")[0]) as image:
                self.assertEqual(image.size, tuple(map(int, icon["sizes"].split("x"))))

    def test_formats_and_sizes(self):
        ET.parse(ROOT / "images/favicon.svg")
        ET.parse(ROOT / "images/safari-pinned-tab.svg")
        for name, size in [("favicon-16x16.png", 16), ("favicon-32x32.png", 32),
                           ("apple-touch-icon.png", 180), ("mstile-150x150.png", 150)]:
            with Image.open(ROOT / "images" / name) as image:
                self.assertEqual(image.size, (size, size))
        with Image.open(ROOT / "favicon.ico") as icon:
            self.assertEqual(icon.ico.sizes(), {(16, 16), (32, 32), (48, 48), (64, 64)})
        config = ET.parse(ROOT / "images/browserconfig.xml")
        for element in config.iter():
            if "src" in element.attrib:
                self.assertTrue((ROOT / element.attrib["src"].split("?")[0].lstrip("/")).exists())


if __name__ == "__main__":
    unittest.main()
