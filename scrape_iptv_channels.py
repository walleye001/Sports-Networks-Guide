#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Scrape only US/CA channels from https://iptv.tv/trex-iptv-channels-list/
using explicit row prefixes (US|, USA|, CA|). Writes IPTVChannels.json.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from datetime import datetime

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("Install deps:\n  pip install requests beautifulsoup4", file=sys.stderr)
    sys.exit(1)

SOURCE_URL = "https://iptv.tv/trex-iptv-channels-list/"

PREFIX_RE = re.compile(r"^\s*(US|USA|CA)\s*\|\s*(.+?)\s*$", re.IGNORECASE)
BANNER_RE = re.compile(r"^#+\s*[A-Z0-9\s&!]+#+$")
STOPWORDS = {
    "ENGLISH","FRENCH","SPANISH","PORTUGUESE","ARABIC","HINDI","PUNJABI",
    "MOVIES","MOVIE","SPORTS","KIDS","NEWS","MUSIC","ENTERTAINMENT",
    "DOCUMENTARY","RELIGION","RELIGIOUS","SHOPPING","TEST",
    "ADULT","XXX","CINEMA","GENERAL","INTERNATIONAL"
}

def is_valid_name(name: str) -> bool:
    name = name.strip()
    if not name or len(name) <= 1:
        return False
    # drop single letters and obvious category words
    if re.fullmatch(r"[A-Za-z]", name):
        return False
    if name.upper() in STOPWORDS:
        return False
    if BANNER_RE.match(name):
        return False
    return True

def parse_text_fragments(soup: BeautifulSoup):
    """
    The site markup sometimes appears as generic spans (view-source style).
    To be robust, scan all text fragments for 'US| ...' or 'CA| ...' lines.
    """
    for txt in soup.stripped_strings:
        if BANNER_RE.match(txt):
            continue
        m = PREFIX_RE.match(txt)
        if not m:
            continue
        cc, name = m.group(1).upper(), re.sub(r"\s+", " ", m.group(2)).strip()
        if not is_valid_name(name):
            continue
        yield "US" if cc in ("US", "USA") else "CA", name

def scrape(input_file: Path | None, out_file: Path):
    if input_file:
        html = input_file.read_text(encoding="utf-8", errors="ignore")
        page_url = f"file://{input_file.resolve()}"
    else:
        r = requests.get(SOURCE_URL, timeout=30)
        r.raise_for_status()
        html = r.text
        page_url = SOURCE_URL

    soup = BeautifulSoup(html, "html.parser")

    rows = []
    for country, name in parse_text_fragments(soup):
        rows.append({
            "country": country,
            "channel_name": name,
            "page_url": page_url,
            "scraped_at": datetime.utcnow().replace(microsecond=0).isoformat() + "Z",
        })

    # Dedupe
    seen = set()
    out = []
    for r in rows:
        key = (r["country"], r["channel_name"].lower())
        if key in seen:
            continue
        seen.add(key)
        out.append(r)

    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ Saved {len(out)} channels to {out_file}")

def main():
    p = argparse.ArgumentParser(description="Scrape US/CA channels (prefix-based) to IPTVChannels.json")
    p.add_argument("--input-file", type=Path, help="Local HTML file (optional)")
    p.add_argument("--out", type=Path, default=Path("./IPTVChannels.json"), help="Output JSON file")
    a = p.parse_args()
    scrape(a.input_file, a.out)

if __name__ == "__main__":
    main()
