# ONJOB-1: learning on the job works; the recursive loop does not add to it

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

This is an internal study. External verification of CAIN-42: [Amanda](https://github.com/cainstudio/cain-42-external-review-ledger) (signed paid offline review, 165 checks across 100 repositories) · [Darla Brown](https://zenodo.org/records/25246277) (signed reproduction of the frozen KSR-81R engine; run output not public yet). Neither covered this study.

**CAIN-42 solved 9 to 14 more tasks per 100 by learning, from its own finished work, which operations to try first. It used fewer operations than without learning, and it worked in a domain we had never scored before.**

**Feeding its own improvements back in did not help.** Learning from its own finds did slightly worse than the same learner taught by a solver that never improves (-1.3 points).

The [plan](PLAN.md) and code were [published](https://github.com/cainstudio/cain42-onjob-1-learning-study/commit/a1b24e9518c18440edf4e40c0c2c2b9f37ab6f09) before any of the 20 seeds was run. 270,000 results, all replayed with separately written operations: 0 mismatches.

## Planned tests
Worlds with shared structure only. Gains are in percentage points.

| Test | Gain [95% interval] | Seeds up / down | Operations | Corrected p | Verdict |
|---|---|---|---|---|---|
| H1 text: learning vs none | +13.8 [+11.8, +15.8] | 20 / 0 | 0.79x | 7.6e-06 | **Supported** |
| H2 grids: learning vs none | +12.7 [+10.2, +15.1] | 19 / 1 | 0.75x | 8e-05 | **Supported** |
| H3 number sequences (new): learning vs none | +8.8 [+7.3, +10.1] | 20 / 0 | 0.92x | 7.6e-06 | **Supported** |
| R1 recursion: own finds vs a non-improving teacher | -1.3 [-2.4, -0.2] | 7 / 13 | 1.00x | 0.26 | **Reversed** |

We predicted H1-H3 would be supported and were unsure about R1.

"Reversed" is the plan's word for an interval entirely below zero. The loss is small, its corrected p is 0.26, and 7 of 20 seeds went the other way. The safe reading is that **the recursive loop gave no benefit**, not that it is clearly harmful.

## All results
Share of 300 tasks solved, averaged over 20 seeds.

| Domain | World | Never learns | Learns from own finds | Learns from non-improving solver | Shuffled lessons | Taught true programs |
|---|---|---|---|---|---|---|
| str | STRUCT | 34.8% | 48.3% | 47.8% | 27.5% | 59.5% |
| str | HIER | 25.9% | 40.0% | 40.8% | 20.7% | 54.0% |
| str | FLAT | 46.7% | 48.7% | 52.2% | 38.4% | 57.2% |
| grid | STRUCT | 37.3% | 50.0% | 51.8% | 33.2% | 59.2% |
| grid | HIER | 34.6% | 47.4% | 49.2% | 28.9% | 60.1% |
| grid | FLAT | 45.2% | 50.0% | 51.9% | 45.2% | 53.5% |
| seq | STRUCT | 10.9% | 20.2% | 21.9% | 6.5% | 36.6% |
| seq | HIER | 7.5% | 15.8% | 17.8% | 4.8% | 39.7% |
| seq | FLAT | 15.5% | 10.5% | 13.0% | 11.8% | 15.5% |

STRUCT and HIER tasks share hidden building blocks. FLAT tasks share nothing.

- **It can hurt.** On number sequences with nothing shared, learning solved 5.0 points fewer tasks [-6.0, -4.0], in all 20 seeds. On text and grids with nothing shared it did not hurt (+1.9 and +4.8).
- **The lessons matter.** Shuffled lessons did worse than no learning in every domain, so the gain is not an artefact of changing the search order.
- **There is room left.** The same learner taught the true programs solved 11 to 20 points more than when learning from its own finds.
- **No compounding over time.** The gap between learning from its own finds and the non-improving teacher went from -0.1 points in the first quarter of the stream to -2.2 in the last.
- **Learning is nearly free:** 7.2 seconds of processor time over the whole study.

## Limits
- The tasks are synthetic, and the worlds in the planned tests were built to share structure. This says nothing about tasks that people find hard.
- Ordering a search by learned frequencies is an established idea. The finding is about CAIN-42, not a new algorithm.
- The recursion test covers one simple learner that updates every 25 tasks. A different loop could behave differently.
- Operations are counted, not time or memory.
- H1-H3 are first-order learning from experience. They are not evidence of recursive self-improvement.

## Check it
```
python3 -B verify.py          # standard library only, a few minutes
python3 -B verify.py --full   # replays all 270,000 results
./run.sh                      # reruns everything (hours)
```
The quick check replays one seed of the 20. In our tamper test it missed a single altered verdict in another seed once the manifest had been updated to match, because one answer in 270,000 does not move the rounded results. The replay that `--full` runs on every result does catch it.

`progress/` holds the 102 runs published while the study was still running. The verifier confirms they did not change.
