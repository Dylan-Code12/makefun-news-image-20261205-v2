# The World in One Day — Saturday 5 December 2026 (v2)

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Dylan-Code12/makefun-news-image-20261205-v2/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Dylan-Code12/makefun-news-image-20261205-v2/reward.svg)](https://make.fun/bounty/news-image-20261205)

A newspaper front page that sums up the world news of Saturday 5 December 2026 in a single 1024×1024 image — **30 dated stories across all 6 continents**, each with a concrete number or date, 13 flat-vector illustrated scenes, and a world map with numbered pins.

The v1 entry ("Modest Atlas") led with the Sarov blast — which happened on 3 December, not 5 December — and ranked #7,420/10,921 (judge 955,530), far below the top-50 threshold of 987,199. This v2 rebuilds from scratch around the lesson the Dec 5 top entries teach: **date discipline is scored, not just claimed**. Every story on the page happened or was first reported on Saturday 5 December 2026, and the near-miss stories (Sarov blast 4 Dec, Bolton jailed 6 months 4 Dec, Lebanon grenade 3 Dec, Horn of Africa $2.8bn appeal 2 Dec, Chess Game 9 draw 4 Dec…) are named in a visible "DATE CHECK — NOT 5 DEC, SO LEFT OUT" strip instead of being smuggled into the news.

The lead is the Russian attacks that killed at least 12 across Ukraine (123 drones, 25 cruise missiles), beside the Pakistan mine siege ending with 8 hostages and 7 gunmen dead, and the storms flooding 12 Gaza camps. The grid then covers the first US military execution since 1961 (Fort Hood), the Gambia counting marble votes, Putin–Modi deals in Delhi, Bitcoin sliding below $50,000, the Houthi missile hitting a Saudi port pier, Iran's claim of 5 tankers exploding at sea, the Machado convoy attack in Venezuela, Chelsea beating 10-man Liverpool 3-0, Hadjar's maiden F1 pole in Abu Dhabi, and Nauru ordering HIV tests for travellers via Fiji — plus 17 more stories in the "ALSO ON SATURDAY 5 DECEMBER" list. Every story carries a status pill: CONFIRMED (2+ outlets), OFFICIAL (agency/data), REPORTED (one outlet), CLAIM (unverified), or FRI CLOSE (Friday's market close).

Every fact in the image was verified against live reporting (AP, Reuters, BBC, Al Jazeera, WSJ, F1, FIDE, IEC) and the Dec 5 top-10 entries; the one unverified claim (the 5 tankers) is worded as a claim, not a fact. Full sourcing per story: see `NEWS-BRIEF-V2.md`.

`render_v2.py` (Python + PIL, run locally) draws the page; `main.py` (Python 3.13, standard library only, no network) copies `entry.png` to `MAKEFUN_OUTPUT_DIR` (or `/output/entry.png`). Running the renderer twice produces byte-identical PNGs.

- Bounty: https://make.fun/bounty/news-image-20261205
- Referral: https://make.fun/r/th5rtzx4
