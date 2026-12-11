#!/usr/bin/env python3
"""TD 3, Pair B: outcomes (right / wrong / no answer) and total cost per question.

Run from the repository root, offline, no key:
    python TD3/pair_b_outcomes.py
    python TD3/pair_b_outcomes.py --day-traces TD3/traces-day-model.csv --prices TD3/day-prices.csv

Outcome rules (TD 3 statement, Step 2):
- single model: right = value equal to the reference, wrong = another value,
  no answer = no value returned (last attempt of the cell);
- quorum: vote_k_sur_n of skeleton-multi-llm-en.py on the panel; right or wrong
  when a value reaches k votes, no answer when the vote abstains. A member with no
  value stays in n and does not vote. The vote never reads the reference;
- routing rule: the first model that TD2/Pair C/atelier-routage-paire-C.py calls
  for the family of the question, with its result on that question.
Every frequency is out of 20 questions, never out of the answers returned.

API-equivalent cost of one call = (input x input price + output x output price) / 1e6,
USD excl. tax per million tokens; output counted once (reasoning is already in the
output count on Groq). Every attempt counts, retries included; an access failure (HTTP status other
than 200) consumed no tokens and is counted apart. A missing price or
token counter makes the total N/A, never 0.

Total cost per question = calls per question + (wrong / 20) x error cost
                        + (no answer / 20) x abstention cost.
"""
import argparse
import csv
import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
TRACES = ROOT / "TD1" / "traces" / "traces-td1.csv"
CASES = [f"C{i:02d}" for i in range(1, 21)]

OSS_120B = ("groq", "openai/gpt-oss-120b")
OSS_20B = ("groq", "openai/gpt-oss-20b")
COHERE = ("openrouter", "cohere/north-mini-code:free")
QWEN = ("groq", "qwen/qwen3.8-27b")
DOTS = ("openrouter", "dots-studio/dots-3-note-preview:free")

# Prices of 5 October 2026 (docs/methode-cout-en.md). Replaced by day-prices.csv when given.
OLD_PRICES = {
    "openai/gpt-oss-120b": (0.15, 0.60),
    "openai/gpt-oss-20b": (0.075, 0.30),
    "qwen/qwen3.8-27b": (0.80, 4.00),
}
OLD_PRICE_DATE = "2026-10-05"
OLD_PRICE_SOURCE = "docs/methode-cout-en.md (Groq Developer)"

# Use case of Pair B (TD3/decision.md): costs stated as sub-group assumptions.
ERROR_COST = 50.0       # USD per wrong figure shown to a customer
ABSTENTION_COST = 5.0   # USD per question answered by hand instead

# Routing rule of TD 2 (Pair C): question family.
FAMILY = {c: "F1" for c in ("C01", "C04", "C05", "C06", "C07", "C20")}
FAMILY.update({c: "F2" for c in ("C02", "C08", "C09", "C11")})
FAMILY.update({"C10": "F2b"})
FAMILY.update({c: "F3" for c in ("C03", "C12", "C13", "C14")})
FAMILY.update({c: "COMB" for c in ("C15", "C16", "C17", "C18", "C19")})
ROUTE_ID_TO_MODEL = {
    "cohere-north-mini-code-free": COHERE, "dots-3-note-preview-free": DOTS,
    "gpt-oss-20b-groq-free": OSS_20B, "gpt-oss-120b-groq-free": OSS_120B,
    "qwen3.8-27b-groq-free": QWEN,
}


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def read_rows(path, natures=("real",)):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return [r for r in csv.DictReader(handle) if r.get("nature", "real") in natures]


def read_prices(path):
    """day-prices.csv: one row per model; column names detected."""
    prices = {}
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    cols = rows[0].keys()
    model_col = next(c for c in cols if "model" in c.lower())
    in_col = next(c for c in cols if "input" in c.lower())
    out_col = next(c for c in cols if "output" in c.lower())
    date_col = next((c for c in cols if "date" in c.lower()), None)
    src_col = next((c for c in cols if "source" in c.lower()), None)
    meta = {}
    for r in rows:
        meta[r[model_col].strip()] = (r.get(date_col, "") if date_col else "", r.get(src_col, "") if src_col else "")
        try:
            prices[r[model_col].strip()] = (float(r[in_col]), float(r[out_col]))
        except ValueError:
            continue
    return prices, meta


def cells(rows):
    """All attempts and the last attempt per (provider, model, case)."""
    attempts, last = {}, {}
    for r in rows:
        key = (r["provider"], r["model_requested"], r["case_id"])
        attempts.setdefault(key, []).append(r)
    for key, rs in attempts.items():
        last[key] = sorted(rs, key=lambda r: (int(r.get("attempts") or 0), r.get("date_utc", "")))[-1]
    return attempts, last


def value_of(row):
    if not row or row.get("verdict") not in {"correct", "incorrect"} or row.get("value") in {None, ""}:
        return None
    return int(row["value"])


def outcome(value, reference):
    if value is None:
        return "no_answer"
    return "right" if value == reference else "wrong"


def call_cost(row, prices):
    """API-equivalent USD for one attempt, or None when a price or counter is missing."""
    price = prices.get(row["model_requested"])
    if price is None or row.get("tokens_prompt") in {None, ""} or row.get("tokens_completion") in {None, ""}:
        return None
    return (int(row["tokens_prompt"]) * price[0] + int(row["tokens_completion"]) * price[1]) / 1e6


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--day-traces", type=Path, help="traces-day-model.csv (20 lines of the day model)")
    parser.add_argument("--prices", type=Path, help="day-prices.csv; default: prices of 5 October 2026")
    parser.add_argument("--out", type=Path, default=ROOT / "TD3" / "pair-b-outcomes.csv")
    parser.add_argument("--detail", type=Path, default=ROOT / "TD3" / "pair-b-outcomes-per-question.csv")
    args = parser.parse_args()

    rows = read_rows(TRACES)
    day = None
    if args.day_traces:
        # The day model is supplied as replayed rows of the pilot run (nature = replay).
        day_rows = read_rows(args.day_traces, natures=("real", "replay"))
        models = {(r["provider"], r["model_requested"]) for r in day_rows}
        if len(models) != 1:
            raise SystemExit(f"day traces: expected one model, found {models}")
        day = models.pop()
        rows += day_rows
    if args.prices:
        prices, meta = read_prices(args.prices)
    else:
        prices = OLD_PRICES
        meta = {m: (OLD_PRICE_DATE, OLD_PRICE_SOURCE) for m in OLD_PRICES}
        print("WARNING: prices of 5 October 2026; the TD 3 table must use day-prices.csv", file=sys.stderr)

    reference = {}
    for r in rows:
        if r.get("reference") not in {None, ""}:
            reference.setdefault(r["case_id"], set()).add(int(r["reference"]))
    for case in CASES:
        if len(reference.get(case, ())) != 1:
            raise SystemExit(f"{case}: expected one reference, found {reference.get(case)}")
    reference = {c: v.pop() for c, v in reference.items()}

    attempts, last = cells(rows)
    vote = load(ROOT / "skeleton-multi-llm-en.py", "student_skeleton").Orchestrateur.vote_k_sur_n
    routing = load(ROOT / "TD2" / "Pair C" / "atelier-routage-paire-C.py", "pair_c_routing")

    def routed_model(case):
        request = {"family": FAMILY[case], "use": "internal", "can_wait": False,
                   "deadline_minutes": 0, "budget": 0.0}
        result = routing.choose(request, routing.RESOURCES)
        # F2b (C10): the written rule and the code's "checks" require a 2-of-3 quorum
        # (gpt-oss-20b, gpt-oss-120b, qwen) even for the internal dashboard.
        if result["checks"].startswith("2-of-3 quorum"):
            return None
        return ROUTE_ID_TO_MODEL[result["resource"]]

    configs = [
        ("1 gpt-oss-20b alone", "single", [OSS_20B], 1),
        ("2 gpt-oss-120b alone", "single", [OSS_120B], 1),
    ]
    if day:
        configs.append((f"3 {day[1]} alone (day model)", "single", [day], 1))
    configs.append(("4 TD 2 2-of-3 quorum", "quorum", [OSS_120B, COHERE, QWEN], 2))
    if day:
        configs.append(("5 day 2-of-3 quorum", "quorum", [OSS_120B, OSS_20B, day], 2))
    configs.append(("6 TD 2 routing rule (Pair C)", "routing", None, None))
    configs.append(("8 priced 2-of-3 quorum (extra)", "quorum", [OSS_120B, OSS_20B, QWEN], 2))
    configs.append(("7 3-of-5 quorum (optional)", "quorum", [OSS_120B, COHERE, QWEN, OSS_20B, DOTS], 3))

    summary, detail = [], []
    for name, kind, panel, k in configs:
        counts = {"right": 0, "wrong": 0, "no_answer": 0}
        used_rows = []
        for case in CASES:
            ref = reference[case]
            if kind == "single":
                p, m = panel[0]
                val = value_of(last.get((p, m, case)))
                res, note = outcome(val, ref), m
                used_rows += attempts.get((p, m, case), [])
            elif kind == "quorum":
                proposals = []
                for p, m in panel:
                    val = value_of(last.get((p, m, case)))
                    proposals.append(SimpleNamespace(provider=p, model_requested=m, value=val,
                                                     verdict="executed" if val is not None else "error"))
                    used_rows += attempts.get((p, m, case), [])
                decision = vote(None, proposals, k)
                val = decision["value"] if decision["consensus"] else None
                res, note = outcome(val, ref), f"votes={decision['votes']} k={k}"
            else:
                routed = routed_model(case)
                if routed is None:
                    proposals = []
                    for p, m in (OSS_20B, OSS_120B, QWEN):
                        v = value_of(last.get((p, m, case)))
                        proposals.append(SimpleNamespace(provider=p, model_requested=m, value=v,
                                                         verdict="executed" if v is not None else "error"))
                        used_rows += attempts.get((p, m, case), [])
                    decision = vote(None, proposals, 2)
                    val = decision["value"] if decision["consensus"] else None
                    res, note = outcome(val, ref), f"{FAMILY[case]} -> 2-of-3 quorum (20b, 120b, qwen)"
                else:
                    p, m = routed
                    val = value_of(last.get((p, m, case)))
                    res, note = outcome(val, ref), f"{FAMILY[case]} -> {m}"
                    used_rows += attempts.get((p, m, case), [])
            counts[res] += 1
            detail.append({"configuration": name, "case_id": case, "reference": ref,
                           "value": "" if val is None else val, "outcome": res, "note": note})
        models_used = {r["model_requested"] for r in used_rows}
        failures = [r for r in used_rows if str(r.get("http_status")) != "200"]
        usage = [r for r in used_rows if str(r.get("http_status")) == "200"]
        costs = [call_cost(r, prices) for r in usage]
        known = [c for c in costs if c is not None]
        complete = len(known) == len(costs) and costs
        api_total = sum(known) if complete else None
        per_q = api_total / 20 if complete else None
        risk = counts["wrong"] / 20 * ERROR_COST + counts["no_answer"] / 20 * ABSTENTION_COST
        summary.append({
            "configuration": name, "threshold": f"{k} of {len(panel)}" if kind == "quorum" else "",
            "attempts": len(used_rows), "access_failures": len(failures),
            "known_usage_attempts": len(usage), "costed_attempts": len(known),
            "coverage": f"{len(known)}/{len(costs)}",
            "api_equivalent_usd_ex_tax": "N/A" if api_total is None else f"{api_total:.6f}",
            "known_subtotal_usd_ex_tax": f"{sum(known):.6f}" if known and not complete else "",
            "api_equivalent_per_question_usd_ex_tax": "N/A" if per_q is None else f"{per_q:.7f}",
            "correct": counts["right"], "incorrect": counts["wrong"], "abstentions": counts["no_answer"],
            "expected_error_cost_per_question": f"{counts['wrong'] / 20 * ERROR_COST:.2f}",
            "expected_abstention_cost_per_question": f"{counts['no_answer'] / 20 * ABSTENTION_COST:.2f}",
            "total_cost_per_question_usd": "N/A" if per_q is None else f"{per_q + risk:.4f}",
            "price_date": ";".join(sorted({meta.get(m, ("N/A", ""))[0] for m in models_used})),
            "price_source": ";".join(sorted({meta.get(m, ("", "N/A"))[1] for m in models_used})),
        })

    for path, data in ((args.out, summary), (args.detail, detail)):
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(data[0]))
            writer.writeheader()
            writer.writerows(data)
    for s in summary:
        print(json.dumps(s, ensure_ascii=False))


if __name__ == "__main__":
    main()
