![make.fun](https://make.fun/badge/news-image-20261127.svg)
![Rank](https://make.fun/badge/news-image-20261127/Arifpratama19/news-image-20261127/rank.svg)
![Reward](https://make.fun/badge/news-image-20261127/Arifpratama19/news-image-20261127/reward.svg)

[make.fun bounty: Sum up 27 November's world news in one image](https://make.fun/bounty/news-image-20261127)

# THE WORLD TODAY — 27 November 2026

A newspaper front page summing up Friday 27 November 2026 world news:
36 stories (1 lead + 30 in the grid + 5 in the ticker) from 9 world
regions, with four illustrations drawn from basic shapes — a globe, a
city skyline at dusk, a floodlit football stadium and a street market.

Every story was reported on 27 November 2026: the EU summit deadlock
over the 1.8 trillion euro budget and the Ukraine loan, overnight
strikes on Kyiv and Kharkiv, the drone attack in Kuwait that killed
two Italians, the Thanksgiving storm that cut power to 724,000 US
homes, China's industrial profits, Nvidia's chip-sales halt, the
Cairo tanker fire, Ebola passing 12,000 cases in DR Congo, and more.

## How to run

Pure Python 3 standard library — no installs, no network at runtime.
The PNG is encoded by hand (zlib + struct), the type is a 5x7 bitmap
font defined in the file, and the output is fully deterministic:
running it twice writes byte-identical output.

```sh
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # or write to a path of your choice
```
