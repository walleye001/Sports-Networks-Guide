# Sports on TV Today

A lightweight, static sports-schedule viewer. It organizes game listings by league and time, shows reported broadcast-channel names, and can display possible text matches against a separate channel-name reference list.

The site is informational only. It does not stream or host video, provide access to broadcasts, or sell or supply television or IPTV services.

## What it does

- Displays sports listings with league, start time, teams, tags, and channel names.
- Adds ESPN live status, scores, and game clocks directly to matching schedule cards for supported leagues. The **Happening Now** filter uses events the feed currently marks in progress, while **About to start** groups listed games beginning within the next hour.
- Highlights a followed team's game when its listed start is within two hours before or after the current time; that highlight alone does not confirm live status.
- Applies the selected search, league, network, and followed-team filters to live and upcoming groups. Seasonal, alphabetical, and start-time ordering remain available.
- Refreshes live scoreboards every 60 seconds while the page is visible, limits requests to mapped leagues present in the daily schedule, and retains successful scores for up to five minutes if a refresh fails or ESPN asks the page to slow down.
- Groups less-used filters under **More filters**, including Upcoming, followed teams, sort order, and major-network checkboxes. Network options are detected from the schedule JSON's `channels_all` field, not the separate IPTV channel-reference list.
- Includes a **Clear filters** control within **More filters** to reset search, league, network, and time/team filters.
- Shows the current date in Eastern Time at the top of the page. Open **Settings** to change the schedule and channel-reference JSON URLs; those choices are stored in the browser.
- Adds optional animated background accents, while respecting the browser’s reduced-motion preference.
- Lets visitors set or cancel a per-game browser notification for the listed start time. Notifications require browser permission and the page to remain open; they are scheduled reminders, not live game-status alerts.
- Lets visitors follow teams with the star controls on game cards and filter the schedule to followed teams; choices are saved in the browser.
- Offers an **Upcoming** filter and a setting to display game start times in Eastern Time or the visitor’s local time. Schedule times are interpreted as Eastern Time.
- Provides per-game calendar downloads and shareable links under each card's **More** menu. Calendar entries use the listed start time and do not infer game duration.
- Provides compact two-column cards, manual refresh, filtered schedule calendar export, quick links to jump between leagues, and `/` as a keyboard shortcut to focus search. Card layout and export are under **Options**.
- Keeps the listed broadcast channels visible on each card; less-used home/away channel details and approximate matches against `IPTVChannels.json` are collapsed under **Channel details**.
- Approximate channel-name matches do not establish that a channel is available or that any service is authorized.
- Runs as a static page and can be hosted on GitHub Pages or another static web host. No app build step is required.

## Data and operation

`index.html` is the browser-based interface. By default, it loads `sportsmediawatch_tv_today.json` for schedule information and `IPTVChannels.json` for optional channel-name comparisons. In **Settings**, you can set different JSON URLs; those choices are stored in that browser's local storage. The page adds a daily cache-busting value when it fetches the JSON.

This repository contains the site and its generated JSON data. The scraper source and scheduled data-generation workflows are maintained separately in a private repository; the workflows publish generated JSON files here and deploy the public site to the `gh-pages` branch. Schedule data is refreshed daily, and the optional channel-name reference list is refreshed monthly. To run these workflows, the private scraper repository needs a `PUBLIC_REPO_TOKEN` Actions secret with contents-write access to this repository.

To view the checked-in page and JSON files locally, serve the repository directory over HTTP (for example, `python -m http.server 8000`) and open `http://localhost:8000`. Opening `index.html` directly as a local file may prevent the browser from loading the JSON files.

## Data limitations

Schedule and channel information comes from third-party sources and may be incomplete, delayed, inaccurate, unavailable, or changed without notice. Live status uses ESPN's public-facing scoreboard endpoints, which are not a supported developer API; access can be restricted or changed, and browser network or CORS policies may prevent updates. Live events are matched to schedule entries heuristically, so a score can be missed or mismatched. Only leagues with a configured ESPN mapping receive live-score lookups. Channel matching is also approximate. Confirm schedules, scores, and broadcast availability with official leagues, broadcasters, and authorized providers.

[VesperTV's](https://github.com/NoXqc/VesperTV) publicly available sports-mode documentation was reviewed as a reference for source selection, refresh behavior, caching, and rate-limit handling. This site independently uses ESPN scoreboards for live status; it does not reuse VesperTV code or use TheSportsDB as a live-score source. VesperTV notes that TheSportsDB's free tier does not provide the live clock/score detail needed for this view. This project is not affiliated with ESPN, VesperTV, or TheSportsDB.

## Informational use and disclaimer

This project is provided for general informational and educational purposes only. References to channel, network, service, or provider names are descriptive metadata, not recommendations, endorsements, or claims of affiliation. The optional channel-reference data is not an offer or provision of a service. This repository does not provide streaming links, video, playlists, credentials, subscriptions, or instructions for accessing third-party services. It does not verify the authorization, legality, quality, or availability of any third-party service or content.

You are responsible for ensuring that your use of this project and any third-party sources or services complies with applicable law, rights, and terms of service in your jurisdiction. Use only sources and services that you are authorized to access. Third-party names and marks remain the property of their respective owners; their appearance here does not imply affiliation with or approval by those owners.

This software and its data are provided “as is” and “as available,” without warranties of any kind, express or implied, to the maximum extent permitted by law. The project maintainers are not responsible for errors, omissions, interruptions, or decisions made in reliance on the information, or for any loss or damage arising from use of the project or third-party sources, to the extent permitted by law. Nothing in this notice excludes or limits liability where such exclusion or limitation is not permitted by applicable law. This notice is informational and is not legal advice; a disclaimer cannot guarantee protection from liability, and you should consult a qualified attorney about your specific circumstances.
