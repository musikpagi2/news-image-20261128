# news-image-20261128 — "The World Today"

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/musikpagi2/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/musikpagi2/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

A program that draws one dense newspaper front page summing up the world's
news of **Saturday, 28 November 2026** as a 1024x1024 PNG.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png (1024x1024, ~66 KB, well under the 1 MiB gate cap)
```

Python 3.13, standard library only, no network. `main.py` embeds the researched
news as data and renders the page with its own 5x7 bitmap font and its own
PNG encoder — nothing is fetched at runtime.

## The page

- Masthead **THE WORLD TODAY** with dateline "SATURDAY, 28 NOVEMBER 2026"
  and a story count.
- Lead story: Taiwan's local elections and nuclear referendum, held as China
  sent 33 warplanes and 8 warships around the island.
- Three sections — WORLD / POLITICS / MARKETS / TECH / SPORT / CULTURE /
  SCIENCE — 12 items each, every item a headline plus a one-line summary.
- A ticker strip with 6 more briefs, and a sources footer.
- **43 stories in total**, all verified against real reporting of 28 Nov 2026.

## Sources

Every item was checked against reporting dated 28 November 2026 from: AP,
Reuters, AFP, BBC, CNN, Bloomberg, The Times, Al Jazeera, The Guardian,
USGS, Adobe Analytics, the Press Information Bureau of India (IFFI Goa),
One Turn's 28 Nov daily brief, the Algenom daily briefing, the Dev News
Digest (28 Nov 06:00), and the KIMKJ AI nightly report. Market closes are
the Black Friday session of 27 Nov as first reported on 28 Nov (Barron's,
Reuters, CNBC). No item was invented; borderline items dated to other days
were dropped.

## License

MIT — see LICENSE.
