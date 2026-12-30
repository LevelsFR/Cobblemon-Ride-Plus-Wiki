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
    for page in pages:
        parser = Links()
        parser.feed(page.read_text(encoding="utf-8"))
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
