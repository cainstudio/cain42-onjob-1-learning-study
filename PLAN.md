# ONJOB-1 plan: does learning on the job help, and does feeding back its own finds help more?

Written and published before any of seeds 1001-1020 was run.

## Question
CAIN works through a stream of 300 program-finding tasks. Every 25 tasks it recounts which operations appeared in the programs it has found so far, and in what order, and tries likelier ones first from then on. It does no extra searching to learn. Hidden examples are never used for learning.

1. Does this solve more tasks than never learning, for no more total operations?
2. Does the **recursive loop** add anything? LEARN is taught by its own finds, so a better search gives a better next lesson. NOFEED is the same learner on the same schedule, taught by the finds of a solver that never improves.

## Design
- Arms, worlds, costs and limits are described in `onjob.py` and `world.py`.
- Domains: text (`str`) and grids (`grid`), used in development, and integer sequences (`seq`), which is new. For `seq` we checked only that the worlds build and the program runs; no score was looked at.
- 20 seeds, 3 domains, 3 worlds, 5 arms, 300 tasks: 270,000 results. Each seed draws new hidden blocks and new tasks, so the seed is the unit of analysis.

## Planned tests
Worlds with shared structure only (STRUCT and HIER averaged within each seed).

| Test | Comparison | Bar | Prediction |
|---|---|---|---|
| H1 | Text: LEARN - FIXED | 5 points | Supported |
| H2 | Grids: LEARN - FIXED | 5 points | Supported |
| H3 | Sequences: LEARN - FIXED | 5 points | Supported |
| R1 | All three domains: LEARN - NOFEED | 2 points | Unsure |

**Supported** needs all of: the mean gain reaches the bar, the 95% interval (bootstrap over seeds, 10,000 draws) is above zero, and the Holm-corrected p over the four tests (two-sided sign test over seeds) is below 0.05. H1-H3 also need LEARN to use no more total operations than FIXED. **Reversed** means the whole interval is below zero. Otherwise **not supported**.

Secondary, without verdicts: worlds with nothing shared (a small gain is expected at most), shuffled lessons (should not help), room left to the TEACHER arm, recursion by domain, and progress through the stream. If shuffled lessons help by 5 points or more in any domain, we will treat H1-H3 as unexplained, whatever their verdicts.

All results are published, whichever way they go. No seeds will be added or dropped. Failed runs are repeated with the same seed.

## Known before freezing
- In development, learning what to try first helped in every structured world tried on text and grids. Variants that also built functions, weighted hard finds more, kept exploring, or retried old failures did no better, so they are not included.
- Two development worlds with this exact code: text, FIXED 16.7%, LEARN 43.3%, NOFEED 42.3%; grids, FIXED 12.3%, LEARN 32.0%, NOFEED 24.7%.

## What a positive result would and would not mean
H1-H3 would show first-order learning from experience on synthetic tasks built to share structure. Ordering a search by learned frequencies is an established idea; the claim is about CAIN, not a new algorithm. Only R1 bears on recursive self-improvement, and only in this narrow sense. Neither would change the project's status: AGI not established, RSI experimental, independent external replications 0.
