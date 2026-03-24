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
import time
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
    if re.fullmatch(r"[A-Za-z]", name):
        return False
    if name.upper() in STOPWORDS:
        return False
    if BANNER_RE.match(name):
        return False
    return True

def parse_text_fragments(soup: BeautifulSoup):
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

def fetch_html(url: str) -> str:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.google.com/"
    }

    # First attempt with requests + retries
    for attempt in range(3):
        try:
            r = requests.get(url, headers=headers, timeout=30)
            if r.status_code == 200:
                return r.text
            if r.status_code == 403:
                break
        except requests.RequestException:
            pass
        time.sleep(2)

    # Fallback to cloudscraper if blocked
    try:
        import cloudscraper
        scraper = cloudscraper.create_scraper()
        r = scraper.get(url, headers=headers, timeout=30)
        r.raise_for_status()
        return r.text
    except Exception as e:
        raise RuntimeError(f"Failed to fetch page after retries and cloudscraper fallback: {e}")

def scrape(input_file: Path | None, out_file: Path):
    if input_file:
        html = input_file.read_text(encoding="utf-8", errors="ignore")
        page_url = f"file://{input_file.resolve()}"
    else:
        html = fetch_html(SOURCE_URL)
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
    print(f"Saved {len(out)} channels to {out_file}")

def main():
    p = argparse.ArgumentParser(description="Scrape US/CA channels (prefix-based) to IPTVChannels.json")
    p.add_argument("--input-file", type=Path, help="Local HTML file (optional)")
    p.add_argument("--out", type=Path, default=Path("./IPTVChannels.json"), help="Output JSON file")
    a = p.parse_args()
    scrape(a.input_file, a.out)

if __name__ == "__main__":
    main()
