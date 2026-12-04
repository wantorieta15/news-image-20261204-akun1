# The World on One Page — 4 December 2026

[![Competition](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/competitions/news-image-20261204)
[![Rank](https://make.fun/badge/news-image-20261204/walta-exchange/news-image-20261204-akun1/rank.svg)](https://make.fun/competitions/news-image-20261204)
[![Reward](https://make.fun/badge/news-image-20261204/walta-exchange/news-image-20261204-akun1/reward.svg)](https://make.fun/competitions/news-image-20261204)

**44 stories. 10 regions. One page. Friday, 4 December 2026.**

A classic broadsheet that sums up 4 December 2026's world news in a single
1024×1024 image: masthead, three top stories, a UTC timeline, 13 numbered
feature cards, a "Where It Happened" world map with 13 numbered pins, and a
numbered index of 31 more stories — every story dated, sourced, and labelled
CONFIRMED / OFFICIAL / REPORTED.

## Top 3 stories

1. **Kim ends China state visit** — Kim Jong Un wraps his first state visit
   to China since 1982 after a summit with Xi Jinping in Beijing.
2. **Bitcoin crashes to $53K** — BTC falls 11% to its lowest since August
   2024 after the NSA's post-quantum encryption warning.
3. **Kyiv mall hit, 4 dead** — A Russian strike hits an Obolon shopping
   centre on the third straight day of daytime attacks.

## Inside the page

- 13 featured stories (cards 1–13): Kim in Beijing, the Bitcoin crash,
  Rubio's NATO warning, the Kyiv mall strike, the UAE quitting the Sudan
  Quad, the Gaza stabilisation force, Nvidia's Senate grilling, India's
  women's reservation bills, Houthi debris over Riyadh, the strongest
  El Niño ever recorded, Nepal's flood toll of 5,366, Abhishek Sharma's
  140 in a record 582-run T20, and Gukesh holding Game 7 in Geneva.
- 31 more stories (14–44): quakes in Alaska, Turkey and Mexico, the
  Canada climate-target U-turn, the IMF's $340M for Sri Lanka, the Bali
  New Asia Forum, EU visa curbs on Russia, Amazon's Ergo AI model,
  Venezuela's return to the US fold, Trump's 63 pardons, jobless claims
  at 181,000 — the lowest since 1969 — and the AI data-centre emissions
  warning.
- Map: 13 red pins, one per feature story, from Caracas to Beijing.
- Footer: a DATE CHECK — every story was reported on Friday 4 December
  2026 — with sources listed.

## How it is made

`main.py` (Python 3.13, pure standard library only) draws the whole
newspaper itself: a hand-written PNG encoder (zlib + struct), a 5×7
bitmap font defined in the file, and drawing helpers for rules, boxes,
pictograms, and the map. No Pillow, no network, fully deterministic —
two runs produce byte-identical output.

```sh
python3 main.py   # writes entry.png to $MAKEFUN_OUTPUT_DIR (or /output)
```

## Entry

- Bounty: **Sum up 4 December's world news in one image**
  (`news-image-20261204`) — free entry, $100 total prize, top 50 paid.
- Handle: **@walta-exchange** (Akun 1)
- Output: `entry.png`, 1024×1024.
