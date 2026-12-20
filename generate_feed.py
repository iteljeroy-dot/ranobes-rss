#!/usr/bin/env python3
"""Generate an RSS 2.0 feed from the Ranobes Updates page.

This uses conservative selectors and fails loudly if Ranobes changes its HTML,
rather than publishing a misleading empty feed. The public feed is written to
feed.xml for GitHub Pages.
"""
from __future__ import annotations

import os
import re
import sys
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from feedgen.feed import FeedGenerator

BASE = os.getenv("RANOBES_BASE", "https://ranobes.net").rstrip("/")
UPDATES_URL = os.getenv("RANOBES_UPDATES_URL", BASE + "/updates/")
OUT = os.getenv("RSS_OUTPUT", "feed.xml")
LIMIT = int(os.getenv("RSS_LIMIT", "40"))
UA = os.getenv("HTTP_USER_AGENT", "Mozilla/5.0 (compatible; RanobesRSS/1.0; +https://github.com/)")


def absolute_http(url: str) -> str:
    full = urljoin(BASE + "/", url)
    p = urlparse(full)
    if p.scheme not in ("http", "https") or p.netloc != urlparse(BASE).netloc:
        raise ValueError(f"Unexpected non-Ranobes URL: {full}")
    return full


def clean_text(node) -> str:
    return re.sub(r"\s+", " ", node.get_text(" ", strip=True)).strip()


def main() -> int:
    response = requests.get(
        UPDATES_URL,
        headers={"User-Agent": UA, "Accept": "text/html,application/xhtml+xml"},
        timeout=30,
    )
    response.raise_for_status()
    if "text/html" not in response.headers.get("Content-Type", "text/html"):
        raise RuntimeError("Ranobes did not return HTML")

    soup = BeautifulSoup(response.text, "html.parser")

    # Ranobes uses novel links under /novels/<id>-<slug>.html on listing pages.
    seen: set[str] = set()
    entries: list[dict[str, str]] = []
    for a in soup.select('a[href*="/novels/"]'):
        href = a.get("href", "").strip()
        if not re.search(r"/novels/\d+[^\s]*\.html", href):
            continue
        link = absolute_http(href)
        if link in seen:
            continue
        title = clean_text(a)
        if not title:
            # The title may be in a nearby heading/card.
            parent = a.find_parent(["article", "div", "li"])
            title = clean_text(parent) if parent else ""
        if not title:
            continue

        card = a.find_parent(["article", "li"]) or a.parent
        image = card.select_one("img[src], img[data-src]") if card else None
        image_url = ""
        if image:
            image_url = image.get("src") or image.get("data-src") or ""
            if image_url:
                image_url = urljoin(BASE + "/", image_url)

        # Include nearby descriptive text (often chapter name/update time).
        summary = clean_text(card) if card else title
        summary = summary[:1200]
        entries.append({"title": title, "link": link, "summary": summary, "image": image_url})
        seen.add(link)
        if len(entries) >= LIMIT:
            break

    if not entries:
        raise RuntimeError(
            "No novel cards found on Ranobes Updates page. The site may have changed "
            "its HTML or blocked automated access; refusing to publish an empty feed."
        )

    fg = FeedGenerator()
    fg.id(UPDATES_URL)
    fg.title("Ranobes — Latest Novel Updates")
    fg.link(href=UPDATES_URL, rel="alternate")
    fg.link(href=BASE, rel="via")
    fg.description("Latest novel and chapter updates from Ranobes.")
    fg.language("en")
    fg.lastBuildDate(datetime.now(timezone.utc))

    for item in entries:
        fe = fg.add_entry()
        fe.id(item["link"])
        fe.title(item["title"])
        fe.link(href=item["link"])
        fe.description(item["summary"])
        if item["image"]:
            fe.enclosure(item["image"], 0, "image/jpeg")

    fg.rss_file(OUT, pretty=True)
    print(f"Wrote {OUT} with {len(entries)} novel entries from {UPDATES_URL}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
