"""Build compact, frequency-scaled word clouds from local titles and abstracts.

Only terms occurring at least MIN_FREQUENCY times are eligible, capped at MAX_WORDS.
Images are optimized indexed PNGs; no browser JavaScript.
"""
import hashlib
import json
import math
import os
import random
import subprocess
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
MIN_FREQUENCY = 8
MAX_WORDS = 28
PALETTE = ["#245a63", "#2f5d7c", "#3a7665", "#5a6f8c", "#7c6f8e", "#9a7b4f"]
RANDOM_SEED = 20260916
BACKGROUND = "#FFFFFF"
MARGIN = 36
WORD_GAP = 16


def select_terms(terms):
    return [term for term in terms if term["count"] >= MIN_FREQUENCY][:MAX_WORDS]


def local_source():
    result = subprocess.run(["git", "config", "--local", "--get", "wordcloud.source"],
                            cwd=ROOT, capture_output=True, encoding="utf-8")
    if not result.stdout.strip():
        return None
    source = (ROOT / result.stdout.strip()).resolve()
    if source.is_relative_to(ROOT):
        raise ValueError("Keep the full publication list outside the website repository.")
    return source


def corpus():
    source = local_source()
    if source is None:
        raise RuntimeError("Configure wordcloud.source before rebuilding. Existing images are unchanged.")
    papers = yaml.safe_load(source.read_text(encoding="utf-8"))
    selected = yaml.safe_load((ROOT / "_data/publications.yml").read_text(encoding="utf-8"))
    # Keep the full list in its original order, applying updates to selected papers.
    by_title = {p["title"]: p.get("abstract", "") for p in papers}
    for paper in selected:
        by_title[paper["title"]] = paper.get("abstract") or by_title.get(paper["title"], "")
    return [{"title": title, "abstract": abstract} for title, abstract in by_title.items()]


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


def render(terms, width, height, stem):
    fontfile = font_path()
    selected = select_terms(terms)
    if not selected:
        raise RuntimeError("No terms meet the frequency threshold")
    high, low = selected[0]["count"], selected[-1]["count"]
    largest = width * .15
    smallest = largest / 5.5
    for scale in (1, .95, .9, .85, .8, .75, .7):
        placed = []
        for index, term in enumerate(selected):
            # Normalize the observed range, with stronger contrast than square-root sizing.
            weight = (term["count"] - low) / (high - low) if high != low else 1
            size = round((smallest + (largest-smallest) * weight ** 1.25) * scale)
            font = ImageFont.truetype(fontfile, size)
            bbox = font.getbbox(term["term"])
            w, h = bbox[2] - bbox[0] + WORD_GAP, bbox[3] - bbox[1] + WORD_GAP
            for step in range(6500):
                angle = step * .17 + index * .55
                radius = step * .13
                x = round(width / 2 + math.cos(angle) * radius * width / height - w / 2)
                y = round(height / 2 + math.sin(angle) * radius - h / 2)
                box = (x, y, x+w, y+h)
                if x < MARGIN or y < MARGIN or x+w > width-MARGIN or y+h > height-MARGIN:
                    continue
                if any(overlaps(box, p["box"]) for p in placed):
                    continue
                placed.append({"term": term["term"], "box": box, "font": font,
                               "bbox": bbox, "size": size, "weight": weight})
                break
        if len(placed) == len(selected):
            break
    if len(placed) != len(selected):
        raise RuntimeError("Cannot place all terms without overlap")
    image = Image.new("RGB", (width, height), BACKGROUND)
    draw = ImageDraw.Draw(image)
    rng = random.Random(RANDOM_SEED)
    for word in placed:
        x, y, _, _ = word["box"]
        left, top, _, _ = word["bbox"]
        colors = PALETTE[:3] if word["weight"] >= .4 else PALETTE[3:]
        inset = WORD_GAP // 2
        draw.text((x + inset - left, y + inset - top), word["term"],
                  font=word["font"], fill=rng.choice(colors))
    # Indexed PNG beat lossless WebP in this text-only artwork comparison.
    image.quantize(colors=96, method=Image.Quantize.MEDIANCUT).save(stem.with_suffix(".png"), optimize=True)
    return {"width": width, "height": height, "words": len(placed),
            "min_font_size": min(w["size"] for w in placed),
            "max_font_size": max(w["size"] for w in placed),
            "png_bytes": stem.with_suffix(".png").stat().st_size}


def main():
    papers = corpus()
    terms = frequencies(papers)
    desktop = render(terms, 1200, 650, ROOT / "images/research-wordcloud")
    mobile = render(terms, 720, 680, ROOT / "images/research-wordcloud-mobile")
    paths = [ROOT / "images" / (stem + ext)
             for stem in ("research-wordcloud", "research-wordcloud-mobile")
             for ext in (".png",)]
    asset_hash = hashlib.sha256(b"".join(p.read_bytes() for p in paths)).hexdigest()[:16]
    manifest = {"corpus_hash": fingerprint(papers), "asset_hash": asset_hash,
                "publications": len(papers), "abstracts": sum(bool(p["abstract"]) for p in papers),
                "min_frequency": MIN_FREQUENCY, "max_words": MAX_WORDS,
                "palette": PALETTE, "random_seed": RANDOM_SEED,
                "terms": select_terms(terms), "desktop": desktop, "mobile": mobile}
    (ROOT / "_data/research_wordcloud.yml").write_text(yaml.safe_dump(manifest, sort_keys=False), encoding="utf-8")
    print(f"Generated {desktop['words']} terms (frequency >= {MIN_FREQUENCY}), "
          f"desktop PNG {desktop['png_bytes']} bytes; mobile {mobile['png_bytes']} bytes.")


if __name__ == "__main__":
    main()
