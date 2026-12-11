#!/usr/bin/env python3
"""TD 3: configuration table on the data of the day (11/12/2026).

Run from the root of the repository:
    python TD3/build_table.py
    python TD3/build_table.py --withdrawn openai/gpt-oss-120b --out TD3/modified-case-table.csv

Reads TD1/traces/traces-td1.csv (real), TD3/traces-day-model.csv (replay),
TD3/day-prices.csv (prices of the day) and the group's vote_k_sur_n.
No network. Writes TD3/configuration-table.csv by default.
"""
import argparse
import csv
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
TD1_TRACES = "TD1/traces/traces-td1.csv"
DAY_TRACES = "TD3/traces-day-model.csv"
PRICES = "TD3/day-prices.csv"
CASES = [f"C{i:02d}" for i in range(1, 21)]

M120 = ("groq", "openai/gpt-oss-120b")
M20 = ("groq", "openai/gpt-oss-20b")
COH = ("openrouter", "cohere/north-mini-code:free")
QWEN = ("groq", "qwen/qwen3.8-27b")
DAY = ("openrouter", "inclusionai/ling-3.0-flash-sante:free")

# Routing rule of TD 2, internal dashboard: the model chosen by the code
# TD2/Pair C/atelier-routage-paire-C.py (cheapest eligible free route) on each
# question, which is the first model of each family in TD2/Pair C/TD2_groupC.md.
FAMILY = {**{c: "F1" for c in ("C01", "C04", "C05", "C06", "C07", "C20")},
          **{c: "F2" for c in ("C02", "C08", "C09", "C11")},
          "C10": "F2b",
          **{c: "F3" for c in ("C03", "C12", "C13", "C14")},
          **{c: "COMB" for c in ("C15", "C16", "C17", "C18", "C19")}}
RULE_FIRST = {"F1": [COH], "F2": [M120], "F2b": [M20], "F3": [COH], "COMB": [M20]}
RULE_NEXT = {"F1": [("openrouter", "dots-studio/dots-3-note-preview:free"), M20],
             "F2": [QWEN], "F3": [("openrouter", "dots-studio/dots-3-note-preview:free"), M20],
             "COMB": [M120], "F2b": [M120, QWEN]}


def read_csv(rel):
    with (ROOT / rel).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load_vote():
    spec = importlib.util.spec_from_file_location("skeleton", ROOT / "skeleton-multi-llm-en.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return lambda proposals, k: module.Orchestrateur.vote_k_sur_n(None, proposals, k)


def load_prices():
    prices = {}
    for r in read_csv(PRICES):
        key = (r["provider"], r["model_id"])
        try:
            prices[key] = (float(r["input_usd_per_million"]), float(r["output_usd_per_million"]),
                           r["price_date"], r["price_source"])
        except ValueError:
            prices[key] = None  # no paid route of the exact same model: N/A
    return prices


def withdraw(rows, model):
    """Modified case: every call to `model` is refused before any answer (HTTP 404)."""
    out = []
    for r in rows:
        if r["model_requested"] != model:
            out.append(r)
            continue
        if r["attempts"] not in ("", "1"):
            continue  # one refused call per question
        out.append(dict(r, value="", verdict="not_executed", http_status="404",
                        error="model withdrawn (modified case of the day)", tokens_prompt="",
                        tokens_completion="", tokens_reasoning="", cost_native="", sql=""))
    return out


def build(withdrawn=None):
    td1 = read_csv(TD1_TRACES)
    day = read_csv(DAY_TRACES)
    rows = td1 + day
    if withdrawn:
        rows = withdraw(rows, withdrawn)
    prices = load_prices()
    vote = load_vote()
    reference = {r["case_id"]: int(r["reference"]) for r in td1}

    by_member = {}  # (provider, model, case) -> list of rows in file order
    for r in rows:
        by_member.setdefault((r["provider"], r["model_requested"], r["case_id"]), []).append(r)

    def calls(member, case):
        return by_member.get((member[0], member[1], case), [])

    def last(member, case):
        rs = calls(member, case)
        return rs[-1] if rs else None

    def answered(r):
        return r is not None and r["verdict"] in ("correct", "incorrect") and r["value"] != ""

    def proposal(member, case):
        r = last(member, case)
        ok = answered(r)
        return SimpleNamespace(provider=member[0], model_requested=member[1],
                               value=int(r["value"]) if ok else None,
                               verdict="executed" if ok else "error")

    def single(member):
        def decide(case):
            r = last(member, case)
            return (int(r["value"]) if answered(r) else None), [member]
        return decide

    def quorum(panel, k):
        def decide(case):
            d = vote([proposal(m, case) for m in panel], k)
            return (d["value"] if d["consensus"] else None), panel
        return decide

    def rule(case):
        fam = FAMILY[case]
        used = []
        for member in RULE_FIRST[fam] + RULE_NEXT[fam]:
            used.append(member)
            r = last(member, case)
            if answered(r):
                return int(r["value"]), used
            if r is None or r["http_status"] not in ("404",):
                return None, used  # TD 1: 429 retries already in the traces, no fallback was run
        return None, used

    configs = [
        ("1 gpt-oss-20b alone", "openai/gpt-oss-20b", "1 of 1", single(M20)),
        ("2 gpt-oss-120b alone", "openai/gpt-oss-120b", "1 of 1", single(M120)),
        ("3 day model alone", "inclusionai/ling-3.0-flash-sante:free", "1 of 1", single(DAY)),
        ("4 quorum of TD 2", "openai/gpt-oss-120b; cohere/north-mini-code:free; qwen/qwen3.8-27b",
         "2 of 3", quorum([M120, COH, QWEN], 2)),
        ("5 quorum of the day", "openai/gpt-oss-120b; openai/gpt-oss-20b; inclusionai/ling-3.0-flash-sante:free",
         "2 of 3", quorum([M120, M20, DAY], 2)),
        ("6 routing rule of TD 2 (internal dashboard)",
         "F1, F3: cohere; F2: gpt-oss-120b; F2b (C10) and COMB: gpt-oss-20b",
         "first model per family", rule),
        ("7 3-of-5 quorum (optional)",
         "openai/gpt-oss-120b; openai/gpt-oss-20b; cohere/north-mini-code:free; qwen/qwen3.8-27b; dots-studio/dots-3-note-preview:free",
         "3 of 5", quorum([M120, M20, COH, QWEN, ("openrouter", "dots-studio/dots-3-note-preview:free")], 3)),
        ("8 priced 2-of-3 quorum (extra)", "openai/gpt-oss-120b; openai/gpt-oss-20b; qwen/qwen3.8-27b",
         "2 of 3", quorum([M120, M20, QWEN], 2)),
    ]

    table = []
    for name, panel, threshold, decide in configs:
        attempts = failures = known = costed = 0
        tin = tout = 0
        cost = 0.0
        cost_na = False
        natures, dates, sources, spends, files = set(), set(), set(), [], set()
        correct = incorrect = abstain = 0
        for case in CASES:
            value, used = decide(case)
            if value is None:
                abstain += 1
            elif value == reference[case]:
                correct += 1
            else:
                incorrect += 1
            for member in used:
                for r in calls(member, case):
                    attempts += 1
                    natures.add(r["nature"])
                    files.add(DAY_TRACES if member == DAY else TD1_TRACES)
                    if r["tokens_prompt"] == "" or r["tokens_completion"] == "":
                        if r["http_status"] in ("401", "404", "429"):
                            failures += 1  # refused before any answer: cost 0
                        else:
                            cost_na = True  # no status and no counter: N/A
                        continue
                    known += 1
                    i, o = int(r["tokens_prompt"]), int(r["tokens_completion"])
                    tin += i
                    tout += o
                    spends.append(r["cost_native"])
                    p = prices.get(member)
                    if p is None:
                        cost_na = True
                        continue
                    costed += 1
                    cost += (i * p[0] + o * p[1]) / 1_000_000
                    dates.add(f"{member[1]} {p[2]}")
                    sources.add(p[3])
        assert correct + incorrect + abstain == 20
        native = [s for s in spends if s != ""]
        if spends and len(native) == len(spends):
            spend = f"{sum(float(s) for s in native):.6f}"
            spend_ev = "cost_native of every answered call"
        else:
            spend = "0"
            spend_ev = ("cost_native = 0 on the OpenRouter :free calls; Groq calls on the Groq Free plan with "
                        "no payment method (README.md, TD1/results/five-model-summary-en.csv access_used, 2026-10-21)")
        if "replay" in natures:
            spend_ev += "; day-model lines are replay: counters of the run that produced them, not a consumption of the day"
        table.append({
            "configuration": name, "panel": panel, "threshold": threshold,
            "nature": " + ".join(sorted(natures)),
            "attempts": attempts, "access_failures": failures,
            "known_usage_attempts": known, "costed_attempts": costed,
            "coverage": f"{costed}/{known}",
            "input_tokens": tin, "output_tokens": tout,
            "api_equivalent_usd_ex_tax": "N/A" if cost_na else f"{cost:.6f}",
            "known_subtotal_usd_ex_tax": f"{cost:.6f}" if cost_na and costed else "",  # empty: no costed call
            "api_equivalent_per_question_usd_ex_tax": "N/A" if cost_na else f"{cost / 20:.8f}",
            "actual_spend_usd_ex_tax": spend, "actual_spend_evidence": spend_ev,
            "correct": correct, "incorrect": incorrect, "abstentions": abstain,
            "price_date": "; ".join(sorted(dates)) or "N/A",
            "price_source": "; ".join(sorted(sources)) + ("" if not cost_na else
                            "; no paid route of the exact same model for cohere / day model (TD3/day-prices.csv)"),
            "trace_file": "; ".join(sorted(files)),
            "limitations": "twenty questions of one test bench; one run per model; frequencies are x of 20",
        })
    return table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--withdrawn", help="model withdrawn in the modified case, e.g. openai/gpt-oss-120b")
    parser.add_argument("--out", default="TD3/configuration-table.csv")
    args = parser.parse_args()
    table = build(args.withdrawn)
    with (ROOT / args.out).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(table[0]))
        writer.writeheader()
        writer.writerows(table)
    for row in table:
        print(f"{row['configuration'][:45]:45} attempts={row['attempts']:3} fail={row['access_failures']} "
              f"cov={row['coverage']:6} cost={row['api_equivalent_usd_ex_tax']:>9} "
              f"sub={row['known_subtotal_usd_ex_tax']:>9} per_q={row['api_equivalent_per_question_usd_ex_tax']:>11} "
              f"R/W/N={row['correct']}/{row['incorrect']}/{row['abstentions']}")
    print(f"written: {args.out}")


if __name__ == "__main__":
    main()
