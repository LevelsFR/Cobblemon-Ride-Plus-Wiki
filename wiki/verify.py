#!/usr/bin/env python3
"""Verify generated wiki links and the downloadable starter pack."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile
import json

SITE = Path(__file__).resolve().parents[1] / "_site"

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        self.urls.extend(value for key, value in attrs if key in ("href", "src") and value)

def main():
    pages = list(SITE.rglob("*.html"))
    if not pages:
        raise SystemExit("No generated pages")
    index = json.loads((SITE / "search-index.json").read_text(encoding="utf-8"))
    if len(index) != len(pages):
        raise SystemExit("Search index does not match generated pages")
    for entry in index:
        if not (SITE / entry["url"]).is_file():
            raise SystemExit(f"Missing search result: {entry['url']}")
    for page in pages:
        parser = Links()
        document = page.read_text(encoding="utf-8")
        for component in ("topbar", "theme-toggle", "sidebar", "search-results"):
            if component not in document:
                raise SystemExit(f"Missing {component} in {page}")
        parser.feed(document)
        for url in parser.urls:
            parts = urlsplit(url)
            if not parts.scheme and parts.path and not (page.parent / unquote(parts.path)).exists():
                raise SystemExit(f"Broken link in {page}: {url}")
    with ZipFile(SITE / "rideplus-starter.zip") as archive:
        if json.loads(archive.read("pack.mcmeta"))["pack"]["pack_format"] != 48:
            raise SystemExit("Unexpected pack format")
        json.loads(archive.read("data/cobblemonrideplus/seat_tuning/absol.json"))
    print(f"Verified {len(pages)} pages and the starter pack")

if __name__ == "__main__":
    main()
