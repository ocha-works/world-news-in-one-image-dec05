# world-news-in-one-image-dec05
[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/ocha-works/world-news-in-one-image-dec05/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/ocha-works/world-news-in-one-image-dec05/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A newspaper front page drawn in pure Python that sums up the world's news
of Saturday, 5 December 2026 in a single 1024x1024 image: the hostage
attack on the Reko Diq mine in Pakistan, tankers ablaze near the Strait of
Hormuz, Iran's claim about the lost US F-16, the Fujian tunnel fire,
Russian strikes on Kyiv, floods in Gaza's camps, the Gambian presidential
election, and Trump's pick for press secretary. Every story is dated to
5 December 2026; sources are listed in SOURCES.md.

The image is drawn from scratch with a hand-built 5x7 bitmap font and
simple geometric pictograms — no external libraries, no network, no image
files are read. `generate_image.py` builds the picture; `main.py`
regenerates it, validates the PNG structure, and writes it to the output
directory.

## Run it

```sh
python3 main.py
```

With `MAKEFUN_OUTPUT_DIR` set, the image is written to
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`).

<sub>Entered on [make.fun](https://make.fun/?ref=yhjp53pb&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards</sub>
