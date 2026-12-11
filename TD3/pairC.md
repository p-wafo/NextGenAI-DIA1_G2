# TD 3 - Analysis (Pair C)

Use case, cost of an error (E = 50 USD) and cost of an abstention (A = 5 USD) are those of Pair B, see [decision.md](decision.md).
All figures come from [pair-b-outcomes.csv](pair-b-outcomes.csv), with the prices of [day-prices.csv](day-prices.csv) (Groq Developer, checked 2026-12-02) and the tokens of [traces-td1.csv](../TD1/traces/traces-td1.csv).

Total cost per question = calls per question + (wrong / 20) x E + (no answer / 20) x A.

## 1. Tipping point

### 1.1 gpt-oss-20b alone (line 1) against the recommended quorum (line 8)

| Line | Configuration | Calls per question (USD excl. tax) | Wrong | No answer |
|---|---|---:|---:|---:|
| 1 | gpt-oss-20b alone | 0.0002077 | 1 of 20 (C02) | 0 of 20 |
| 8 | 2-of-3 quorum 120B + 20B + Qwen | 0.0015286 | 0 of 20 | 0 of 20 |

Both lines have no abstention, so only E moves. We write the two totals as equal:

0.0002077 + (1/20) x E = 0.0015286 + (0/20) x E

(1/20) x E = 0.0013209

**E = 0.026 USD**

**Reading.** Above an error cost of 2.6 cents, the quorum costs less per question than gpt-oss-20b alone. Our use case sets E at 50 USD, about 1,900 times the tipping point, so the recommendation holds.

### 1.2 gpt-oss-120b alone (line 2) against the quorum (line 8)

Both lines have 0 wrong of 20 and 0 no answer of 20, so E and A cancel out and cannot change this comparison. The number that can move is the error frequency of gpt-oss-120b alone, written p, the quorum being kept at its observed 0 of 20:

0.0003775 + p x 50 = 0.0015286

**p = 0.000023**, about one error in 43,000 questions.
