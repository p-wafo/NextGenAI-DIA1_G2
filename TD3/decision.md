# TD 3, Step 2: the decision (Pair B)

All figures come from [pair-b-outcomes.csv](pair-b-outcomes.csv) and [pair-b-outcomes-per-question.csv](pair-b-outcomes-per-question.csv), rebuilt from the repository root, offline, with:

```
python TD3/pair_b_outcomes.py --day-traces TD3/traces-day-model.csv --prices TD3/day-prices.csv
```

Sources: [traces-td1.csv](../TD1/traces/traces-td1.csv) (nature `real`, 106 rows), [traces-day-model.csv](traces-day-model.csv) (day model `inclusionai/ling-3.0-flash-sante:free`, 20 rows, nature `replay` of the 25 September 2026 pilot run, same prompt fingerprints as TD 1), prices of [day-prices.csv](day-prices.csv) dated 2 December 2026. The cost columns of the official configuration table belong to Pair A; the figures below must match them.

## Use case

**A revenue figure shown to a customer** in their account space (for example, "your revenue with us last quarter").

| Cost | Value | Where it comes from |
|---|---:|---|
| One error | **50 USD** | Sub-group assumption: a wrong figure seen by a customer triggers a complaint, about one hour of support and account management to correct it and apologise. In a company, the business supplies this figure. |
| One abstention | **5 USD** | Sub-group assumption: an analyst computes the figure by hand with the reference SQL, about ten minutes. |

These two numbers are assumptions, not measurements. The tipping point below shows how far they can move before the decision changes.

## Outcomes on the twenty questions

Right = value equal to the reference; wrong = another value; no answer = no value returned, or the vote abstains. For a quorum, `vote_k_sur_n` decides without the reference; a member with no value stays in n and does not vote. Each line sums to 20.

| Line | Configuration | Right | Wrong | No answer | API-equivalent per question (USD excl. tax) | Coverage |
|---|---|---:|---:|---:|---:|---|
| 1 | gpt-oss-20b alone | 19 of 20 | 1 of 20 (C02) | 0 of 20 | 0.0002077 | 20/20 |
| 2 | gpt-oss-120b alone | 20 of 20 | 0 of 20 | 0 of 20 | 0.0003775 | 20/20 |
| 3 | ling-3.0-flash-sante alone (day model) | 18 of 20 | 2 of 20 (C18, C19) | 0 of 20 | N/A | 0/20 |
| 4 | TD 2 2-of-3 quorum (120B, Cohere, Qwen) | 17 of 20 | 0 of 20 | 3 of 20 (C15, C17, C19) | N/A, known subtotal 0.026419 for the batch | 38/58 |
| 5 | Day 2-of-3 quorum (120B, 20B, Ling) | 20 of 20 | 0 of 20 | 0 of 20 | N/A, known subtotal 0.011703 for the batch | 40/60 |
| 6 | TD 2 routing rule (Pair C) | 20 of 20 | 0 of 20 | 0 of 20 | N/A, known subtotal 0.004863 for the batch | 12/22 |
| 8 | Priced 2-of-3 quorum (120B, 20B, Qwen), extra line | 20 of 20 | 0 of 20 | 0 of 20 | **0.0015286** | 58/58 |

Coverage = costed attempts / attempts with known usage. Access failures (HTTP 429) consumed no tokens and are counted apart: 2 for 20B (C18, C19, retried successfully), 6 for Qwen. N/A comes from models without a documented paid route of the exact same model: Cohere, Dots and Ling. For Ling, `day-prices.csv` states that **no endpoint serves this model** on 2 December 2026.

Routing rule (line 6): the code of [atelier-routage-paire-C.py](../TD2/Pair%20C/atelier-routage-paire-C.py) gives the same model as the written rule on each question: Cohere on F1 and F3 (10 questions), gpt-oss-120b on F2 (4), gpt-oss-20b on the combinations (5). On F2b (C10), both the written rule and the code's `checks` require a 2-of-3 quorum (gpt-oss-20b, gpt-oss-120b, qwen3.8-27b) even for the internal dashboard: the three models are called, which gives 24 attempts, as in Pair A's table. Its 20 of 20 is in-sample: the rule was built from these same twenty questions, so this score does not test it.

## Total cost per question

Total = calls per question + (wrong / 20) x 50 + (no answer / 20) x 5, in USD.

| Line | Calls | Errors | Abstentions | Total | Allowed for a customer figure? |
|---|---:|---:|---:|---:|---|
| 1 gpt-oss-20b alone | 0.0002077 | 2.50 | 0.00 | **2.5002** | no: single model without a check |
| 2 gpt-oss-120b alone | 0.0003775 | 0.00 | 0.00 | **0.0004** | no: single model without a check |
| 4 TD 2 quorum | N/A | 0.00 | 0.75 | **N/A** | yes, but 3 of 20 abstentions |
| 5 day quorum | N/A | 0.00 | 0.00 | **N/A** | not deployable: Ling has no endpoint today |
| 8 priced quorum | 0.0015286 | 0.00 | 0.00 | **0.0015** | yes |

## Recommendation

**Line 8: 2-of-3 quorum of gpt-oss-120b, gpt-oss-20b and qwen3.8-27b, k = 2, on the Groq Developer routes.**

- **Check:** the 2-of-3 vote, plus the population check of TD 2 ([c02-population-check.sql](../TD2/sql/c02-population-check.sql)) when the elected value is 0: if the filter of the reference population is not empty, the figure is not shown and goes to an analyst.
- **When the vote abstains or a member is unavailable:** no figure is shown; an analyst computes it (cost of an abstention). No single model answers alone, including as a fallback.
- **Why not line 2**, which is cheaper and right on 20 of 20: a figure shown to a customer requires a quorum or a deterministic check. 20 of 20 is an observation of this batch, not an error rate: the 95 % Wilson interval of an error rate observed as 0 of 20 goes up to 16.1 %, which at 50 USD per error is up to 8.05 USD per question.
- **Why not lines 4, 5, 6:** line 4 abstains on 3 of 20 questions (0.75 USD per question in abstentions alone) and its calls are not fully priced; line 5 relies on a model that no endpoint serves today; line 6 sends 10 of 20 questions to Cohere, which has no documented paid route, and its own rule asks for a quorum on customer figures.
- **Tipping point (line 1 against line 8):** 0.0002077 + (1/20) x E = 0.0015286 gives E = **0.026 USD**. For any error cost above 2.6 cents, the quorum is cheaper than gpt-oss-20b alone. Lines 2 and 8 have the same wrong count (0 of 20), so the error cost cannot move that comparison: only the error frequency can, and the quorum is required here for this use case anyway.
- **Scale:** at 48,000 requests per year (method of `methode-cout-en.md`), line 8 costs about 73 USD excl. tax in API equivalent, against 18 USD for gpt-oss-120b alone. The 55 USD gap is the price of the check, less than two errors at 50 USD.

**Real spend:** 0 for the TD 1 calls only with evidence of the free plans used (Pair A, actual spend column); the API equivalent above is what a company would pay on the paid routes, not what the sub-group spent.

## Limits

- Twenty questions, one database, one run per model: every frequency above is an observation of this batch, not an error rate, a permanent ranking or an error bound guaranteed by the quorum.
- The day model's rows are replayed from the 25 September pilot run: they are not consumption of the day.
- The costs of an error and an abstention are sub-group assumptions.
- The API equivalent assumes plain text, no context cache and no billed tool; it is not an invoice.
- Line 8 was not in the TD 2 work: its outcomes are computed from existing traces with the same vote, without new calls.

Prepared with the help of an AI assistant; Pair B re-ran the script and checked each figure against the trace lines.
