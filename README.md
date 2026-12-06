# World News — Sunday 6 December 2026

[![make.fun · u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/xsrazy/makefun-news-6dec/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/xsrazy/makefun-news-6dec/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

A newspaper front page that sums up Sunday 6 December 2026's world news
in one image, built for the [make.fun](https://make.fun) bounty
**u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1** —
"Today's News in One Image: sum up Sunday 6 December 2026 in a single
page".

## The seven stories

| Card | Story |
|------|-------|
| LEAD — PAKISTAN | Siege at Reko Diq copper mine enters third day (Reuters / AP) |
| THE GAMBIA | Gambia votes as Barrow seeks a third term (Reuters) |
| CUBA | Canadian pilot drops leaflets over Havana (AP) |
| USA — ECONOMY | US shed 6,000 jobs in November (AP / Bureau of Labor Statistics) |
| GULF — BACKGROUND | US F-16 down near Strait of Hormuz; pilot rescued (US Central Command) |
| SPORT — NBA | Thompson passes Allen for third on NBA three-point list (AP) |
| TECH | Waymo lets teens ride solo in three Florida cities (Waymo) |

Every story on the page names its source and the date 6 December 2026.
Stories first reported on 4–5 December appear only as developments
continuing on 6 December, labelled as such ("enters third day",
"reported Friday", "Background").

## How it works

`main.py` draws the whole front page with code — masthead, one big lead
story, and a 3×2 grid of smaller stories — using only Python's standard
library: an embedded 5×7 bitmap typeface, shape-drawn illustrations, and
a hand-rolled PNG encoder (zlib + struct). No Pillow, no font files, no
photos, no external images, no network access at run time.

The output is fully deterministic: running the script twice produces a
byte-identical PNG.

Revision (fresh build session, 6 December 2026): the masthead gained
classic newspaper furniture — "VOL. I · NO. 6" and "MORNING EDITION"
flanking the title, with thin rules beside the date line — and the
footer colophon was re-anchored so it sits fully inside the page
instead of being clipped by the bottom edge.

Second revision (full rewrite, 6 December 2026): `main.py` was rewritten
from scratch as a pure standard-library program — hand-built rasteriser,
embedded bitmap type, direct PNG encoding — with the same seven stories,
sources and date. The masthead date line is now flanked by thin rules on
both sides.

## Run it

```bash
python3 main.py
```

This writes a 1024×1024 PNG to `/output/entry.png` (creating `/output`
if needed) with file mode `0644`.

## Requirements

- Python 3.12 or 3.13 (standard library only — no Pillow, no font files)

## License

MIT — see [LICENSE](LICENSE).
