# TD 3 — Quantifying and deciding

**Class: DIA1 · Sub-group: DIA1-G2**
**Session: 11 December 2026**
**Pairs:** A — Jolan NALLET--PANG, Tony THEBAUD-PERRIER · B — Pierre-Olivier WAFO BAKAM, Oryssa Stella TALATALA · C — Cecilia Sessi DOSSA, Einstein KADJI DIFFO

All TD 3 work is in [TD3/](../TD3/); the commands are in [TD3/readme.md](../TD3/readme.md). Everything rebuilds offline from a fresh clone, without an API key, from the TD 1 traces [traces-td1.csv](../TD1/traces/traces-td1.csv), the day files [traces-day-model.csv](../TD3/traces-day-model.csv) and [day-prices.csv](../TD3/day-prices.csv) (prices dated 2 December 2026).

## Work attempted and completed

| Step | Pair | Output | Status |
|---|---|---|---|
| 1. Configuration table: calls, tokens, coverage, two cost columns | A | [build_table.py](../TD3/build_table.py), [configuration-table.csv](../TD3/configuration-table.csv), [prices-used.csv](../TD3/prices-used.csv) | done; the committed CSV is not the latest output of the script (see Failures) |
| 2. Outcomes and decision for a use case | B | [decision.md](../TD3/decision.md), [pair_b_outcomes.py](../TD3/pair_b_outcomes.py), [pair-b-outcomes.csv](../TD3/pair-b-outcomes.csv), [pair-b-outcomes-per-question.csv](../TD3/pair-b-outcomes-per-question.csv) | done |
| 3. Tipping point, uncertainty, limits | C | [pairC.md](../TD3/pairC.md) | tipping points done; Wilson interval and limits only on slide 3 |
| 4. Cross-reviews | B on C, C on A | [review-B.md](../TD3/review-B.md), [review-A](../TD3/review-A) | done; no review written by Pair A |
| 5. Modified case (gpt-oss-120b withdrawn) | A | computed by `build_table.py --withdraw`, not written up in a file | partial |
| 6. Three slides | all | [slides file to add] | done, see the slides |

**Use case:** a revenue figure shown to a customer in their account space. One error costs **50 USD** (complaint and correction), one abstention **5 USD** (an analyst runs the reference SQL). Both are sub-group assumptions.

## Results

Total cost per question = calls per question + (wrong / 20) x 50 + (no answer / 20) x 5, from [decision.md](../TD3/decision.md):

| Configuration | Calls per question (API equivalent, USD) | Right / wrong / no answer | Total per question | Allowed for a customer figure? |
|---|---:|---|---:|---|
| gpt-oss-20b alone | 0.0002077 | 19 / 1 / 0 | 2.5002 | no |
| gpt-oss-120b alone | 0.0003775 | 20 / 0 / 0 | 0.0003775 | no: single model without a check |
| TD 2 2-of-3 quorum (120B, Cohere, Qwen) | N/A (Cohere has no price) | 17 / 0 / 3 | N/A | yes |
| Day 2-of-3 quorum (120B, 20B, Ling) | N/A (Ling has no price and no endpoint) | 20 / 0 / 0 | N/A | not deployable |
| **2-of-3 quorum 120B, 20B, Qwen** | **0.0015286** | **20 / 0 / 0** | **0.0015286** | **yes** |

**Recommendation:** the 2-of-3 quorum of gpt-oss-120b, gpt-oss-20b and qwen3.8-27b, plus the population check of TD 2 when the elected value is 0; when the vote abstains, no figure is shown and an analyst computes it. Fully priced: 58 of 58 calls with known usage costed. The real spend stays N/A: the Groq calls carry no native cost and the repository has no dated evidence of the free plan.

**Robustness** ([pairC.md](../TD3/pairC.md)):
- Tipping point: the quorum beats gpt-oss-20b alone as soon as an error costs more than **0.026 USD** (0.0002077 + E/20 = 0.0015286).
- Against gpt-oss-120b alone, both have 0 wrong of 20: E cannot separate them, so the choice rests on the rule for customer figures.
- 95 % Wilson interval: 0 wrong of 20 still allows an error rate up to **16.1 %** (slide 3).

**Modified case** (gpt-oss-120b withdrawn, every call HTTP 404 at cost 0), from `python TD3/build_table.py --prices TD3/day-prices.csv --withdraw openai/gpt-oss-120b --out TD3/modified-case-table.csv --prices-out TD3/modified-case-prices-used.csv`: the recommended quorum keeps 0 wrong answers, but 20B and Qwen must now agree, so it abstains on 7 questions (C02, C15–C20). Calls fall to 0.0011512 USD per question, the total rises to **1.7512 USD per question**: the withdrawal costs about 1.75 USD per question for this use case. The configuration stays the recommended one; replacing 120B by another priced model would need new calls.

## Successes

- **Two independent scripts agree:** Pair A's `build_table.py` and Pair B's `pair_b_outcomes.py` give the same attempts, coverage and costs for the shared lines; Pair B aligned the routing line with Pair A's table during the review (24 attempts, coverage 12/22).
- **The costs are checked by hand:** Pair C recomputed the 120B line from the tokens ([review-A](../TD3/review-A): (12,814 x 0.33 + 4,677 x 0.71) / 1,000,000 = 0.00754929 USD); Pair B recomputed both tipping points ([review-B.md](../TD3/review-B.md)).
- **N/A is kept wherever a price or a counter is missing** (Cohere, Dots, Ling), with coverage and a labelled known subtotal, never 0.
- **The decision follows from the error cost:** 20B alone is the cheapest in calls, but its one error on C02 costs 2.50 USD per question, ten thousand times its calls.

## Failures

- **The committed table has only the six single models.** `build_table.py` computes 13 lines (quorums, routing rule, escalations), but `configuration-table.csv` was not rebuilt and committed after Part A2 (found by Pair C in [review-A](../TD3/review-A)). Rebuild with the command of [readme.md](../TD3/readme.md).
- **The analysis was not finished:** [pairC.md](../TD3/pairC.md) has the tipping points, but the Wilson interval, the reading at the upper bound and the limits appear only on slide 3 (raised in [review-B.md](../TD3/review-B.md)).
- **No review by Pair A, and file names out of convention:** `review-A` has no `.md` extension; the hand calculation in [readme.md](../TD3/readme.md) is left as a placeholder.
- **The modified case is not written up**, even though the script computes it.
- **`vote-quorum.py` was deleted by mistake** in the TD 3 commit `998cc73`; it belongs to TD 2 and should be restored (`git checkout 998cc73~1 -- vote-quorum.py`).

## Observed causes and hypotheses

- **Errors cost far more than calls.** At 50 USD per error, the cheapest configuration in calls is the most expensive in total as soon as it makes one error.
- **The quorum works because 120B, 20B and Qwen rarely fail on the same question;** it does not remove shared errors (C02: 20B and Dots both return 0 in TD 2), hence the population check on a 0.
- **An escalation (120B + 20B, then Qwen on disagreement) would give the same 20 of 20 for about 0.0006 USD per question** (line computed by `build_table.py`); hypothesis: it is the cheaper deployment if one extra latency step on disagreement is acceptable.

## Limitations

- Twenty questions on one test database, not independent and not drawn from real traffic: no general error rate, no permanent ranking, no error bound guaranteed by a quorum. 0 wrong of 20 still allows up to 16.1 % (95 % Wilson).
- The costs of an error and of an abstention are assumptions.
- The API equivalent assumes no context cache and no billed tool; it is not an invoice.
- The routing rule's 20 of 20 is in-sample: it was built from these same questions.

## Replayed and synthetic examples

- **Replayed:** the 20 rows of the day model `inclusionai/ling-3.0-flash-sante:free` ([traces-day-model.csv](../TD3/traces-day-model.csv), `nature = replay`), from the pilot run of 25 September 2026; they are not consumption of the day.
- **Synthetic:** the 20 HTTP 404 rows of the modified case, generated by `build_table.py --withdraw`; no call was made.
- All other rows are the real calls of TD 1 (`nature = real`).

## AI assistance and contributions

AI assistants were used for the scripts and part of the writing; every figure was rerun and checked by hand by at least one other pair.

| Member | Pair | Contribution |
|---|---|---|
| Jolan NALLET--PANG | A | day files, Part A1 of `build_table.py` (single-model lines, cost rules, prices used), readme |
| Tony THEBAUD-PERRIER | A | Part A2 of `build_table.py` (quorums, routing rule, escalations, `--withdraw` for the modified case) |
| Pierre-Olivier WAFO BAKAM | B | use case and decision, `pair_b_outcomes.py`, outcomes tables, review of Pair C |
| Oryssa Stella TALATALA | B | use case and decision, review of Pair C |
| Cecilia Sessi DOSSA | C | tipping points, analysis, review of Pair A |
| Einstein KADJI DIFFO | C | tipping points, analysis, review of Pair A |

[To be checked by each member: adjust the line that describes your own work.]

### Prompts used

- **Pair A, `build_table.py` Part A1:** [paste the prompt as sent]
- **Pair A, Part A2:** [paste]
- **Pair B:** [paste]
- **Pair C:** [paste]

## Next steps

1. Rebuild and commit `configuration-table.csv` (13 lines), write up the modified case with its table, and fill the hand calculation of the readme.
2. Complete the analysis with the Wilson interval, the reading at the upper bound and the limits.
3. Replace gpt-oss-120b in the panel by another model with a documented paid route and measure it.
4. Add dated evidence of the free plans to fill the real-spend column.
