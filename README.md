
# Sports on TV Today — Frontend

A single‑file React app (no build step) to display your `sportsmediawatch_tv_today.json` from the scraper.

## Quick start

1. Place `index.html` in a repo.  
2. Place your scraper's JSON as `sportsmediawatch_tv_today.json` in the same folder (or host it elsewhere).  
3. Turn on GitHub Pages for the repo (Settings → Pages → Deploy from branch).  
4. Open the site → expand **Data source** and paste your JSON URL if it's not colocated. The app caches the URL in `localStorage` and adds a daily cache‑buster so you get fresh data each day.

## JSON schema (expected)

Each item like:

```json
{
  "league": "NHL",
  "time_local": "7:00 pm",
  "away_team": "Toronto Maple Leafs",
  "home_team": "Buffalo Sabres",
  "tags": ["Game 1"],
  "channels_all": ["ESPN+", "Hulu", "SN1", "TVAS2"],
  "home_channels": ["YES"],
  "away_channels": ["FDSN OH"],
  "raw_text": "7:00 pm - Toronto Maple Leafs vs. Buffalo Sabres"
}
```

## Notes

- Mobile-first, Tailwind via CDN
- React + ReactDOM + Babel Standalone (so you can write JSX with no build tool)
- Filtering by league and free-form search across teams, channels, tags
- Safe to host on GitHub Pages (static site)
