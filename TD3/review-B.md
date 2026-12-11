# TD 3 – Cross-review by Pair B of Pair C's tipping point

**Reviewers:** Pair B, Pierre-Olivier WAFO BAKAM and Oryssa Stella TALATALA.
**Reviewed:** [analysis.md](analysis.md), section 1 "Tipping point", at commit `82cbb4a` (11/12/2026, 15:09).
**Inputs used:** [pair-b-outcomes.csv](pair-b-outcomes.csv) (lines 1, 2 and 8), E = 50 USD and A = 5 USD from [decision.md](decision.md).

## What we recomputed

| Item | Pair C's value | Our recomputation | Result |
|---|---|---|---|
| 1.1 Line 1 vs line 8, number that moves = E | E = 0.026 USD | 0.0002077 + (1/20) × E = 0.0015286 → E = 20 × 0.0013209 = **0.026418 USD** | ✔ same value |
| 1.1 Position of the use case | about 1,900 times the tipping point | 50 / 0.026418 = **1,893** | ✔ |
| 1.2 Line 2 vs line 8, number that moves = error frequency p of gpt-oss-120b alone | p = 0.000023, one error in 43,000 | (0.0015286 − 0.0003775) / 50 = **0.00002302**, i.e. one error in **43,437** questions | ✔ |
| Inputs read in the table | line 1: 0.0002077, 1 of 20 wrong; line 2: 0.0003775; line 8: 0.0015286, 0 of 20 wrong | same values in `pair-b-outcomes.csv` and in Pair A's `build_table.py` output | ✔ |

## What we found

1. **The two tipping points are right**, with figures read in the table and a sentence saying which configuration applies on each side.
2. **1.2 rests on an assumption** that should be written next to the equation: the quorum's error frequency is kept at its observed 0 of 20. With the same 0 of 20, gpt-oss-120b alone and the quorum cannot be separated by E; only p moves, as Pair C states.
3. **The analysis is not complete yet** (at 15:09): the 95 % interval and the re-reading of the decision at its upper bound, and the limits, are missing. Expected figures, for Pair C to check:
   - the decision uses "0 of 20 wrong" for line 8: Wilson 95 % interval **0 % to 16.1 %**;
   - at the upper bound: 0.161 × 50 = **8.05 USD** of errors per question for the quorum. Line 2 has the same observed 0 of 20 and the same interval, so the bound alone does not separate them; the recommendation of line 8 rests on the rule "a customer figure needs a quorum or a deterministic check", not on a measured difference.

## What was fixed

- Nothing to fix in the two tipping-point values.
- Findings 2 and 3 were sent to Pair C (Cecilia) to add the assumption, the interval, the upper-bound reading and the limits.
- During the review, Pair B aligned line 6 (routing rule) with Pair A's table: C10 uses the 2-of-3 quorum required by the written rule, 24 attempts, coverage 12/22, known subtotal 0.004863 USD. Lines 1, 2 and 8, used by the tipping point, are unchanged.
