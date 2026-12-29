# TD 2 — Vote and route

**Class: DIA1 · Sub-group: DIA1-G2**
**Session: 18 November 2026 · Pack: 2026-11-18-students-7**
**Members: Pierre-Olivier WAFO BAKAM, Oryssa Stella TALATALA, Hugo HOUPPE, Cecilia Sessi DOSSA, Einstein KADJI DIFFO, Tony THEBAUD-PERRIER, Jolan NALLET--PANG**

All TD 2 work is in [TD2/](../TD2/). The three parts are gathered in [TD2/TD2.md](../TD2/TD2.md); each pair's own files and cross-reviews are in [Pair A](../TD2/Pair%20A/), [Pair B](../TD2/Pair%20B/) and [Pair C](../TD2/Pair%20C/). Every figure below is computed offline from the TD 1 traces [traces-td1.csv](../TD1/traces/traces-td1.csv) (106 rows, `nature = real`) and the references [reference-td1.csv](../TD1/reference-td1.csv); no new model call was made in TD 2.

## Work attempted and completed

| Part | Pair | Output | Status |
|---|---|---|---|
| 1. k-of-n vote, 2-of-3 panel against 3-of-5 quorum | A | [TD2_groupe_A.md](../TD2/Pair%20A/TD2_groupe_A.md), `vote_k_sur_n` in [skeleton-multi-llm-en.py](../skeleton-multi-llm-en.py), `vote-quorum.py`, [vote-td2.jsonl](../TD2/vote-td2.jsonl), [vote-2of3-vs-3of5.jsonl](../TD2/vote-2of3-vs-3of5.jsonl) | done; `vote-quorum.py` missing from the repository since 11 December (see Failures) |
| 2. Shared wrong value (wrong consensus) | B | [TD2_groupB.md](../TD2/TD2_groupB.md), [wrong-consensus.md](../TD2/wrong-consensus.md), [sql/](../TD2/sql/), [pair_b_check.py](../TD2/pair_b_check.py) and its [output](../TD2/pair_b_check-output.txt) | done |
| 3. Routing rule and simulator | C | [TD2_groupC.md](../TD2/Pair%20C/TD2_groupC.md), [atelier-routage-paire-C.py](../TD2/Pair%20C/atelier-routage-paire-C.py), outputs [before](../TD2/Pair%20C/simu-avant-paire-C.txt) and [after](../TD2/Pair%20C/simu-apres-paire-C.txt) | done |
| Cross-reviews | A, B, C | A on B and C: [reviewB.md](../TD2/Pair%20A/reviewB.md), [reviewC.md](../TD2/Pair%20A/reviewC.md) · B on A and C: [ReviewA.md](../TD2/Pair%20B/ReviewA.md), [ReviewC.md](../TD2/Pair%20B/ReviewC.md) · C on A and B: [review_A](../TD2/Pair%20C/review_A), [review_B](../TD2/Pair%20C/review_B) | done |

## Results

### Part 1: the vote

Rule: n = 3 models of three families (`gpt-oss-120b`, `north-mini-code`, `qwen3.8-27b`), k = 2 fixed before reading the answers; a member in error (HTTP 429, invalid or rejected SQL) stays in n without a vote; if no value reaches k, the vote abstains. The reference is read only after the decision.

| Indicator | 2-of-3 panel | 3-of-5 quorum (all five TD 1 models) |
|---|---|---|
| Coverage | 17 / 20 = 85 % | 17 / 20 = 85 % |
| Accuracy of the values returned | 17 / 17 = 100 % | 17 / 17 = 100 % |
| Abstentions | C15, C17, C19 | C02, C15, C17 |
| Wrong consensus | 0 | 0 |

The two quorums have the same scores but abstain on different questions: 3-of-5 recovers C19 (20B and Dots join 120B on 1990) and loses C02 (20B and Dots share the wrong value 0, so 590320 and 0 both get 2 votes, below k = 3).

### Part 2: the wrong consensus on C02

Exactly one shared wrong value exists among the 100 cells: **C02** (customers exactly 25 years old on 2026-09-25), where `gpt-oss-20b` and `dots-3-note-preview` both return **0** against the reference **590320** cents.

- **Cause, proved in SQL:** two different `WHERE` errors with the same effect. 20B keeps the reference date without subtracting 25 years (window ]2025-09-25 ; 2026-09-25], nobody); Dots keeps one birth date and adds an order-day filter (no order that day). Each filter selects an empty set, and `COALESCE(SUM(...), 0)` turns it into 0.
- **Delta query** ([c02-delta.sql](../TD2/sql/c02-delta.sql)): six customers and 82 order lines account for the whole gap of 590320 cents; an independent recomputation on the CSV files finds the same.
- **Check that detects it:** count the population behind the amount ([c02-population-check.sql](../TD2/sql/c02-population-check.sql)). Reference: 6 customers, 82 lines; both faulty filters: 0. A zero with a non-empty reference population is escalated. True zeros (C06, C14) pass.

### Part 3: the routing rule

One section per family of TD 1, first model = the cheapest model 100 % correct on the family, a check per use (internal dashboard, customer figure, amount paid out) and a fallback:

| Family | First model | TD 1 evidence |
|---|---|---|
| F1 period (C01, C04–C07, C20) | Cohere :free | 6/6 |
| F2 age at a date (C02, C08, C09, C11) | GPT-OSS 120B | 4/4 (20B 3/4, wrong on C02) |
| F2b age at the order (C10) | GPT-OSS 20B, with a 2-of-3 quorum even internally | 1/1, a single cell |
| F3 products (C03, C12–C14) | Cohere :free | 4/4 for all five models |
| Combinations (C15–C19) | GPT-OSS 20B | 5/5 |

The simulator adapted by Pair C gives, for each request, an action, a resource, a cash cost, the checks and a reason citing the TD 1 cells.

## Successes

- **The scripts reproduce the stored outputs.** Rerun on 17 December 2026 from a fresh clone: [pair_b_check.py](../TD2/pair_b_check.py) gives an output identical to [pair_b_check-output.txt](../TD2/pair_b_check-output.txt); [atelier-routage-paire-C.py](../TD2/Pair%20C/atelier-routage-paire-C.py) reproduces [simu-apres-paire-C.txt](../TD2/Pair%20C/simu-apres-paire-C.txt); `vote-quorum.py`, restored from commit `998cc73~1`, reproduces [vote-2of3-vs-3of5.jsonl](../TD2/vote-2of3-vs-3of5.jsonl).
- **The vote abstains instead of guessing:** on C15, C17 and C19 the three panel members return three different values, and no figure is returned.
- **The wrong consensus is explained down to the customer**, confirmed three ways (SQL reference, delta query, CSV recomputation), and turned into a check that the routing rule reuses for F2.
- **Every vote and rate was recomputed by another pair**: the three pairs reviewed each other and found no error in the values, vote counts or family rates.

## Failures

- **`vote-quorum.py` broke twice.** Moving it to `TD2/Pair A/` on 18 November stopped it from running (blocking point of [ReviewA.md](../TD2/Pair%20B/ReviewA.md)); it was moved back to the root on 19 November (`59f71a3`). It was then **deleted by mistake** on 11 December in a TD 3 commit (`998cc73`, "Update TD3 build table script"), so the 2-of-3 against 3-of-5 table cannot be reproduced from the current repository. Fix: `git checkout 998cc73~1 -- vote-quorum.py`.
- **Links broken by the move of Pair C's files:** [TD2_groupC.md](../TD2/Pair%20C/TD2_groupC.md) links to `../TD1/results/...`, which from `TD2/Pair C/` points to a folder that does not exist; it should be `../../TD1/results/...` (raised in [ReviewC.md](../TD2/Pair%20B/ReviewC.md)).
- **Review fixes not all applied:** the two `abstain` decisions of the simulator ("budget exhausted", "unknown capability") still give a reason without TD 1 cells, as raised in [reviewC.md](../TD2/Pair%20A/reviewC.md).
- **This report was not delivered at the end of TD 2** (the reviews of 18–19 November note "delivered in `reports/td2.md`: not yet"); it is written afterwards, on 17 December 2026, from the files committed in November.

## Observed causes and hypotheses

- **Age questions concentrate the errors.** C02, C15 and C17 fail for three models of five in TD 1; the combination questions mix a period, products and age 25, which multiplies the chances of an off-by-one at a bound.
- **A larger panel helps only if errors are independent.** 3-of-5 gains C19 but loses C02, because the two models added share the same wrong value. Hypothesis: choosing panel members among models correct on the family, not only from distinct providers, protects better (a 2-of-3 panel of 20B, Cohere and Dots would elect 0 on C02).
- **A consensus on 0 deserves less trust** than a consensus on another amount: 0 is the value of any empty filter.
- **"Last attempt" relies on the row order** of `traces-td1.csv` (raised by Pair C in [review_A](../TD2/Pair%20C/review_A) and [review_B](../TD2/Pair%20C/review_B)); it is correct on our traces, where retries follow their first attempt.

## Limitations

- One database (`boutique.sqlite`, seed 20260925), twenty questions, one run per model: the results describe this batch, not a general error rate, a permanent ranking or a guarantee for any quorum.
- **The routing rule is in-sample:** it was built from the same twenty questions, so its 20 of 20 does not test it. F2b rests on a single cell (C10).
- The prices used by Pair C to order the models (20B 0.075 / 0.30, 120B 0.15 / 0.60 USD per million) are those known in November; TD 3 uses the prices dated 2 December 2026.

## Replayed and synthetic examples

- **Synthetic:** the four examples of `python atelier-vote.py` (agreement, disagreement, unavailable, wrong consensus [0, 0, 100]) and **DEMO-VOTE** of Pair B (one sale on 2026-01-01, `>` against `>=`), constructed teaching material, not model outputs and not the shop database.
- **Simulation:** every line of the routing simulator carries `nature = simulation`; the resources, budgets and availabilities are scenarios, not calls.
- **Real:** every vote, the wrong consensus and the family rates use the TD 1 rows, all `nature = real`. No replayed row is used in TD 2.

## AI assistance and contributions

AI assistants were used, as each part states: Pair B for part of the search, the SQL files and `pair_b_check.py`; Pair C for the adapted simulator and a first draft of the rule. Every figure was rerun and compared with the references by the members.

| Member | Pair | Contribution |
|---|---|---|
| Jolan NALLET--PANG | A — vote | code of the vote and first version of Pair A's write-up, Pair A folder, merge of the markdown files |
| Tony THEBAUD-PERRIER | A — vote | 2-of-3 against 3-of-5 comparison and `vote-quorum.py`, vote results and analysis, review of Pair B, fixes after review |
| Pierre-Olivier WAFO BAKAM | B — wrong consensus | search of the shared wrong value, SQL proof, delta query, population check, `pair_b_check.py`, reviews of Pairs A and C |
| Oryssa Stella TALATALA | B — wrong consensus | same tasks as Pierre-Olivier, worked together; reviews of Pairs A and C |
| Hugo HOUPPE | B — wrong consensus | independent reproduction of every figure with his own queries and script, merged into Pair B's files |
| Cecilia Sessi DOSSA, Einstein KADJI DIFFO | C — routing | routing rule by family, adapted simulator and its outputs, analysis of `choose`, reviews of Pairs A and B |

[To be checked by each member: adjust the line that describes your own work.]

## Next steps

1. Restore `vote-quorum.py` (`git checkout 998cc73~1 -- vote-quorum.py`) and rerun the command of [TD2.md](../TD2/TD2.md) to check that the table is reproduced.
2. Fix the links of `TD2_groupC.md` (`../../TD1/...`) and add the TD 1 cells to the two `abstain` reasons of the simulator, then regenerate `simu-apres-paire-C.txt`.
3. Test the routing rule on questions that were not used to build it.
4. Carry the population check into TD 3 for every figure shown to a customer (done: it is part of the TD 3 decision).
