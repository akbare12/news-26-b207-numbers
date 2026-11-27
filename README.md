[![News Image 20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![Rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b207-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![Reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b207-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

# THE WORLD IN ONE DAY — Thursday 26 November 2026

A newspaper front page summing up 26 November 2026 in one image:
37 stories (3 heroes + 10 cards + 24 ALSO), a dotted tan world map with
numbered pins, a verified "THE DAY IN UTC" strip, a DATE CHECK box of
stories deliberately excluded (they happened on other days), and a
HOW SURE legend (OFFICIAL / CONFIRMED / REPORTED / CLAIM).

Heroes: Macy's 100th Thanksgiving Parade postponed by weather (first
weather postponement ever) · IRGC claims two tankers hit mines in the
Strait (claim unverified) · markets rebound as Trump's tariff salvo
looks softer than feared.

## Build

```sh
python3 gen.py        # renders entry.png (1024x1024, PIL, build time only)
python3 main.py       # copies entry.png to $MAKEFUN_OUTPUT_DIR (stdlib only)
```

`main.py` uses only `os` and `shutil`, so the grader (stdlib-only
environment) can run it. `gen.py` renders the image and self-checks:
title is the largest text, 6-number strip present, every card has art
(>=40% of card height), map is dotted tan (never green), DATE CHECK has
a red border, HOW SURE legend present, a source under every deck,
pins on drawn land with spacing, and no banned phrases.

## Verify

```sh
python3 gen.py && sha256sum entry.png
```
