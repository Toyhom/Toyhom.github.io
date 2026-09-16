"""Build real PNG word clouds from every local publication's title and abstract.

No browser JavaScript or external fonts are needed on the live website.
The center remains clear for the existing, unchanged research summary card.
Run this after updating publications.yml; commit the generated images and manifest.
"""
import hashlib
import json
import math
import os
import subprocess
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]


def corpus():
    papers = yaml.safe_load((ROOT / "_data/publications.yml").read_text(encoding="utf-8"))
    return [{"title": p.get("title", ""), "abstract": p.get("abstract", "")} for p in papers]


def fingerprint(papers):
    return hashlib.sha256(json.dumps(papers, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def frequencies(papers):
    result = subprocess.run(["node", "-e",
        "let s='';process.stdin.setEncoding('utf8');process.stdin.on('data',x=>s+=x);"
        "process.stdin.on('end',()=>console.log(JSON.stringify(require('./scripts/wordcloud_terms.js').frequencies(JSON.parse(s)))));"],
        input=json.dumps(papers), cwd=ROOT, encoding="utf-8", capture_output=True, check=True)
    return json.loads(result.stdout)


def font_path():
    candidates = [os.environ.get("WORDCLOUD_FONT", ""),
                  "C:/Windows/Fonts/arialbd.ttf",
                  "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return candidate
    raise RuntimeError("Set WORDCLOUD_FONT to a bold TrueType font file")


def overlaps(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


def color(word):
    # Same topic families as the original legend, darkened for legible text.
    import re
    if re.search(r"safety|jailbreak|attack|robustness|security|hallucination|risk|conflict", word):
        return "#ac4f59"
    if re.search(r"reasoning|policy|reinforcement|prompt|optimization|reward|thought|rlvr|cognition", word):
        return "#376f9b"
    if re.search(r"dialogue|emotion|empathy|empathetic|generation|persona|personality|history|memory|response", word):
        return "#83659c"
    if re.search(r"evaluation|benchmark|survey|industry|application|query|intent|preference|metric|governance", word):
        return "#987c32"
    return "#367b62"


def render(terms, width, height, reserved, path):
    fontfile = font_path()
    selected = terms[:60]
    for scale in (1, .9, .8, .7, .6, .5):
        placed = []
        for index, term in enumerate(selected):
            size = round((22 + 90 * math.sqrt(term["count"] / selected[0]["count"])) * scale)
            font = ImageFont.truetype(fontfile, size)
            bbox = font.getbbox(term["term"])
            w, h = bbox[2] - bbox[0] + 18, bbox[3] - bbox[1] + 18
            for step in range(9000):
                angle = step * .14 + index * .7
                radius = step * .14
                x = round(width / 2 + math.cos(angle) * radius * width / height - w / 2)
                y = round(height / 2 + math.sin(angle) * radius - h / 2)
                box = (x, y, x+w, y+h)
                if x < 30 or y < 30 or x+w > width-30 or y+h > height-30:
                    continue
                if overlaps(box, reserved) or any(overlaps(box, p["box"]) for p in placed):
                    continue
                placed.append({"term": term["term"], "box": box, "font": font, "bbox": bbox})
                break
        if len(placed) == len(selected):
            break
    if len(placed) != len(selected):
        raise RuntimeError("Cannot place all terms without overlap")
    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    for word in placed:
        x, y, _, _ = word["box"]
        left, top, _, _ = word["bbox"]
        draw.text((x+9-left, y+9-top), word["term"], font=word["font"], fill=color(word["term"]))
    image.save(path, optimize=True)
    return {"width": width, "height": height, "words": len(placed), "reserved": list(reserved)}


def main():
    papers = corpus()
    terms = frequencies(papers)
    if not terms:
        raise RuntimeError("No publication text to render")
    desktop = render(terms, 1600, 1000, (280, 320, 1320, 680), ROOT / "images/research-wordcloud.png")
    mobile = render(terms, 900, 1350, (35, 435, 865, 915), ROOT / "images/research-wordcloud-mobile.png")
    manifest = {"corpus_hash": fingerprint(papers), "publications": len(papers),
                "abstracts": sum(bool(p["abstract"]) for p in papers),
                "desktop": desktop, "mobile": mobile}
    (ROOT / "_data/research_wordcloud.yml").write_text(yaml.safe_dump(manifest, sort_keys=False), encoding="utf-8")
    print(f"Generated desktop/mobile PNGs from {len(papers)} papers; {len(terms)} unique terms.")


if __name__ == "__main__":
    main()
