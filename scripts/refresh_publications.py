"""Refresh official abstracts without inventing missing metadata.

Usage: python scripts/refresh_publications.py [--write]
Default: audit only. --write updates abstracts with verified matching sources.
"""
import argparse
import re
from datetime import date
from difflib import SequenceMatcher
from pathlib import Path

import requests
import yaml
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parents[1]


def normalize(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def fetch_metadata(url):
    session = requests.Session()
    session.mount("https://", HTTPAdapter(max_retries=Retry(
        total=3, backoff_factor=0.5, status_forcelist=[429, 500, 502, 503, 504])))
    response = session.get(url, timeout=30)
    response.raise_for_status()
    if url.startswith("https://api.crossref.org/works/"):
        record = response.json()["message"]
        return (record["title"][0],
                BeautifulSoup(record.get("abstract", ""), "html.parser").get_text(" ", strip=True),
                [" ".join([a.get("given", ""), a.get("family", "")]).strip()
                 for a in record.get("author", [])])
    soup = BeautifulSoup(response.text, "html.parser")
    if url.startswith("https://neurips.cc/virtual/") and soup.select_one(".event-title"):
        def text(selector):
            node = soup.select_one(selector)
            return node.get_text(" ", strip=True) if node else ""
        return (text(".event-title"), text(".abstract-text-inner"),
                [name.strip() for name in text(".event-organizers").split("⋅")])
    title = soup.select_one('meta[name="citation_title"]')
    title = title.get("content", "") if title else ""
    abstract = soup.select_one(".acl-abstract, blockquote.abstract, section.item.abstract, .abstract")
    if abstract:
        heading = abstract.select_one("h2, h5, .descriptor")
        if heading:
            heading.decompose()
        abstract = abstract.get_text(" ", strip=True)
    elif "papers.nips.cc" in url:
        heading = soup.find(lambda tag: tag.name in ("h2", "h3", "h4") and tag.get_text(strip=True) == "Abstract")
        abstract = heading.find_next("p").get_text(" ", strip=True) if heading else ""
    else:
        meta = soup.select_one('meta[name="description"]')
        abstract = meta.get("content", "") if meta else ""
    abstract = re.sub(r"^Abstract\s*:?\s*", "", abstract).strip()
    authors = [m.get("content") for m in soup.select('meta[name="citation_author"]')]
    return title, abstract, authors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = ROOT / "_data/publications.yml"
    papers = yaml.safe_load(path.read_text(encoding="utf-8"))
    verified = 0
    for paper in papers:
        url = paper.get("abstract_source") or next(
            (link["url"] for link in paper.get("links", []) if link["label"] == "Paper"), None)
        if not url:
            print("MISSING SOURCE:", paper["title"])
            continue
        try:
            title, abstract, authors = fetch_metadata(url)
            if SequenceMatcher(None, normalize(title), normalize(paper["title"])).ratio() < 0.9:
                raise ValueError(f"Title mismatch: {title!r}")
            if not any(normalize(author) in ("yihongtang", "tangyihong") for author in authors):
                raise ValueError("Expected author not found; manual review required")
            if len(abstract.split()) < 60:
                raise ValueError("Missing or unexpectedly short abstract; manual review required")
            paper.update(abstract=abstract, abstract_source=url,
                         abstract_verified=str(date.today()), abstract_status="verified")
            verified += 1
            print("VERIFIED:", paper["title"], f"({len(abstract.split())} words)")
        except (requests.RequestException, ValueError) as error:
            print("REVIEW:", paper["title"], str(error))
    if args.write:
        path.write_text(yaml.safe_dump(papers, allow_unicode=True, sort_keys=False,
                                      width=100), encoding="utf-8")
        from build_wordcloud import main as rebuild_wordcloud
        rebuild_wordcloud()
    print(f"Verified {verified}/{len(papers)} abstracts; unresolved entries were left unchanged.")
    if verified != len(papers):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
