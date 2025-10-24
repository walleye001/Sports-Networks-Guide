import os, re, time, json
import requests
from bs4 import BeautifulSoup
from html import unescape

URL = "https://www.sportsmediawatch.com/sports-on-tv-today-games-time-channel/"
HTML_SOURCE = os.environ.get("SMW_HTML_SOURCE", "live")  # "live" or "local"
LOCAL_PATH = "/mnt/data/https___www.sportsmediawatch.com_sports-on-tv-today-games-time-channel_.html"
OUT_PATH = "sportsmediawatch_tv_today.json"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; SMW-TV-Scraper/1.2; +https://example.com/contact)",
    "Accept-Language": "en-US,en;q=0.9",
}

# Heuristics to detect channel groups vs. non-channel tags like (Game 1)
NETWORK_HINTS = {
    "fox", "fs1", "fs2", "fox deportes", "univision", "nbc", "nbcsn", "usa",
    "peacock", "tnt", "tbs", "tru", "espn", "espn+", "espn2", "espnews",
    "accn", "btn", "secn", "longhorn", "prime video", "hulu", "disney+",
    "nba league pass", "nhl power play", "mlb.tv", "golf channel",
    "cbssn", "cbs sports", "paramount+", "apple tv", "nfl network", "nfln",
    # common CA/intl abbreviations (not exhaustive):
    "sn", "sn1", "sn+", "sportsnet", "city", "citytv", "tvas", "tvas2", "tsn", "tsn1", "tsn2", "tsn3", "tsn4", "tsn5", "yes", "msg", "msgsn"
}

NON_CHANNEL_TAGS = re.compile(
    r"\b(Game\s*\d+|Exhibition|Practice|Qualifying|Round|Quarterfinal|Semifinal|Final|Preseason)\b",
    re.IGNORECASE
)

def fetch_html():
    if HTML_SOURCE == "local":
        with open(LOCAL_PATH, "r", encoding="utf-8", errors="ignore") as f:
            raw = f.read()
        # If it's a "view-source" dump (HTML escaped), unescape to real HTML
        if "&lt;" in raw and "&gt;" in raw:
            texty = BeautifulSoup(raw, "html.parser").get_text("\n")
            return unescape(texty)
        return raw
    else:
        time.sleep(0.6)  # be polite
        r = requests.get(URL, headers=HEADERS, timeout=20)
        r.raise_for_status()
        return r.text

def clean(s: str) -> str:
    s = (s or "").strip()
    return re.sub(r"\s+", " ", s)

def extract_time_teams(header_text: str):
    # e.g. "8:00 pm - 2025 World Series: Dodgers vs. Blue Jays ("
    m = re.match(r"\s*([^–-]+?)\s*[-–]\s*(.*)", header_text)
    time_part, rest = (m.group(1).strip(), m.group(2).strip()) if m else (None, header_text.strip())
    rest = rest.rstrip("(").strip()
    # keep tournament labels (World Series) in raw_text only
    teams = re.split(r"\s+vs\.\s+", rest, flags=re.IGNORECASE)
    away, home = (teams[0].strip(), teams[1].strip()) if len(teams) == 2 else (None, None)
    return time_part, away, home

def uniq(seq):
    out, seen = [], set()
    for x in seq:
        x = clean(x)
        if x and x not in seen:
            seen.add(x)
            out.append(x)
    return out

def looks_like_channels(text: str) -> bool:
    t = text.lower()
    if "|" in t or "," in t:
        return True
    if NON_CHANNEL_TAGS.search(t):
        return False
    for hint in NETWORK_HINTS:
        if hint in t:
            return True
    # short-uppercase fallback (e.g., YES, MSG, CITY)
    letters = re.sub(r"[^A-Za-z]", "", text)
    if letters and letters == letters.upper() and 2 <= len(letters) <= 8:
        return True
    return False

def tokenize_channels(text: str):
    # split on commas not within parentheses (defensive), strip bullets/flags
    text = text.replace("🇨🇦", "").replace("🇲🇽", "").replace("🇺🇸", "")
    parts = [clean(p) for p in re.split(r",(?![^\(]*\))", text) if clean(p)]
    return parts

def p_to_markup(p_tag) -> str:
    """
    Convert the <p class="game-entry"> into a simplified inline markup string
    that preserves parentheses AND marks away/home sections so we can
    recover them after tokenization.

    - Replace <span class="away-box"> with [[AWAY]]
    - Replace <span class="home-box"> with [[HOME]]
    - Replace <span class="pipeseparator"> with a literal pipe |
    - Keep inner text of <span class="networkfcolor"> and <a> tags
    """
    # Clone as text we can manipulate
    html = str(p_tag)

    # Normalize common span markers to explicit tokens
    html = re.sub(r'<span[^>]*class="[^"]*\baway-box\b[^"]*"[^>]*>.*?</span>', '[[AWAY]]', html, flags=re.I|re.S)
    html = re.sub(r'<span[^>]*class="[^"]*\bhome-box\b[^"]*"[^>]*>.*?</span>', '[[HOME]]', html, flags=re.I|re.S)
    html = re.sub(r'<span[^>]*class="[^"]*\bpipeseparator\b[^"]*"[^>]*>.*?</span>', '|', html, flags=re.I|re.S)

    # Remove all tags but preserve their text
    text = BeautifulSoup(html, "html.parser").get_text("", strip=False)
    # Keep the parentheses characters as-is (BeautifulSoup already does).
    return text

def parse_game_paragraph(p):
    """
    Extract header (before first '('), then iterate through ALL (...) groups.
    Within groups, watch for [[AWAY]] / [[HOME]] mode markers embedded in text.
    """
    markup = p_to_markup(p)

    # Split into header + all parenthetical groups
    header = []
    groups = []
    buf = []
    inside = False
    for ch in markup:
        if ch == "(":
            if not inside:
                inside = True
                continue
        if ch == ")":
            if inside:
                inside = False
                groups.append(clean("".join(buf)))
                buf = []
                continue
        if inside:
            buf.append(ch)
        else:
            header.append(ch)
    header_text = clean("".join(header))

    time_local, away, home = extract_time_teams(header_text)

    tags = []
    channels_all = []
    home_channels = []
    away_channels = []

    mode = "primary"  # switches when we hit [[AWAY]] / [[HOME]]

    for g in groups:
        if not g:
            continue
        # Detect mode markers; split the group into subsegments
        segs = re.split(r"(\[\[AWAY\]\]|\[\[HOME\]\])", g)
        # Re-apply mode across segments
        for seg in segs:
            if seg == "[[AWAY]]":
                mode = "away"
                continue
            elif seg == "[[HOME]]":
                mode = "home"
                continue

            seg = clean(seg)
            if not seg:
                continue

            if not looks_like_channels(seg):
                # (Game 1), (Exhibition), etc.
                if NON_CHANNEL_TAGS.search(seg):
                    tags.append(seg)
                continue

            tokens = tokenize_channels(seg)
            channels_all.extend(tokens)
            if mode == "away":
                away_channels.extend(tokens)
            elif mode == "home":
                home_channels.extend(tokens)
            # After a concrete subsegment, do not auto-reset mode; the page usually marks each section.
        # reset back to primary for next group
        mode = "primary"

    entry = {
        "league": p.get("data-league"),
        "time_local": clean(time_local),
        "away_team": clean(away),
        "home_team": clean(home),
        "tags": uniq(tags) or None,
        "channels_all": uniq(channels_all),
        "raw_text": header_text
    }
    if away_channels:
        entry["away_channels"] = uniq(away_channels)
    if home_channels:
        entry["home_channels"] = uniq(home_channels)
    return entry

def parse_page(html):
    soup = BeautifulSoup(html, "lxml")
    entries = []
    for p in soup.select("p.game-entry"):
        item = parse_game_paragraph(p)
        # Include only meaningful rows
        if any([item.get("channels_all"), item.get("time_local"), item.get("away_team"), item.get("home_team")]):
            entries.append(item)
    return entries

if __name__ == "__main__":
    html = fetch_html()
    data = parse_page(html)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Wrote {len(data)} entries to {OUT_PATH}")
