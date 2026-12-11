#!/usr/bin/env python3
"""TD 3, Step 1 (Pair A): configuration table with calls, tokens, coverage and two cost columns.

Run from the repo root:

    python td3/build_table.py --prices td3/day-prices.csv --out td3/configuration-table.csv

Rules (enonce-td3-en, methode-cout-en):
- call cost = (tokens_prompt x input_price + tokens_completion x output_price) / 1,000,000, USD excl. tax;
  tokens_completion already includes reasoning, so tokens_reasoning is never added;
- a call refused before any answer (HTTP 401/404/429) stays in attempts at cost 0, HTTP status as proof;
  a network error with no status and no counter costs N/A;
- a missing counter or a missing price is N/A, never 0; a price is used only for the exact same model;
- every trace line is one attempt (retries included); the last attempt settles the verdict;
- API equivalent and actual spend are separate columns, never added;
- cost per question = API equivalent / 20 questions asked.

Standard library + pandas only. No network, no key.
"""
import argparse
from decimal import Decimal
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent          # td3/
ROOT = HERE.parent                              # repo root
NA = "N/A"
N_QUESTIONS = 20
ACCESS_REFUSAL_STATUSES = {"401", "404", "429"}  # refused before any answer: cost 0, status = proof (TD3 statement)
MILLION = Decimal(1_000_000)

COLUMNS = ["configuration", "panel", "threshold", "nature", "attempts", "access_failures",
           "known_usage_attempts", "costed_attempts", "input_tokens", "output_tokens",
           "api_equivalent_usd_ex_tax", "known_subtotal_usd_ex_tax",
           "api_equivalent_per_question_usd_ex_tax", "actual_spend_usd_ex_tax",
           "actual_spend_evidence", "correct", "incorrect", "abstentions", "price_date",
           "price_source", "trace_file", "limitations"]

COMMON_LIMITATIONS = [
    "no cached tokens assumed (plain text, no context cache, no separately billed tool)",
    "tokens_completion already includes reasoning: tokens_reasoning not added",
    "20 questions on one test bench: no general error rate",
]


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------

def repo_path(path):
    """Path as written in the repo (relative to the repo root, real case on disk)."""
    p = Path(path).resolve()
    try:
        return p.relative_to(ROOT).as_posix()
    except ValueError:
        return p.as_posix()


def _read(path):
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def _decimal_or_none(text):
    text = (text or "").strip()
    try:
        return Decimal(text)
    except Exception:
        return None


def load_prices(path):
    """{model_id: {provider, input, output, price_date, price_source, paid_route}}.
    input/output are Decimal (USD per million tokens) or None when no paid route of the exact model."""
    prices = {}
    for row in _read(path).to_dict("records"):
        prices[row["model_id"]] = {
            "provider": row["provider"],
            "paid_route": row["paid_route"],
            "input": _decimal_or_none(row["input_usd_per_million"]),
            "output": _decimal_or_none(row["output_usd_per_million"]),
            "price_date": row["price_date"],
            "price_source": row["price_source"],
            "input_text": row["input_usd_per_million"],    # as written in the price file
            "output_text": row["output_usd_per_million"],
            "source_file": repo_path(path),
        }
    return prices


def load_traces(*paths):
    """All trace lines, one line = one attempt. Adds trace_file and checks the attempt numbering."""
    frames = []
    for path in paths:
        df = _read(path)
        df["trace_file"] = repo_path(path)
        frames.append(df)
    traces = pd.concat(frames, ignore_index=True)
    traces["attempt_no"] = traces["attempts"].astype(int)
    # One line per attempt: the attempt numbers of a (model, case) cell must be 1..n.
    for key, cell in traces.groupby(["provider", "model_requested", "case_id"]):
        numbers = sorted(cell["attempt_no"])
        assert numbers == list(range(1, len(numbers) + 1)), f"attempt numbering broken for {key}: {numbers}"
    return traces


def load_reference(path):
    """{case_id: reference value in cents (int)}."""
    ref = _read(path)
    reference = {r["case_id"]: int(r["revenue_cents"]) for r in ref.to_dict("records")}
    assert len(reference) == N_QUESTIONS, f"expected {N_QUESTIONS} reference values, got {len(reference)}"
    return reference


# ---------------------------------------------------------------------------
# One call
# ---------------------------------------------------------------------------

def call_cost(row, prices):
    """Cost of one trace line. Returns a dict with:
    kind: answered | access_failure | network_error
    has_usage: both token counters present
    input_tokens, output_tokens: int or None
    cost: Decimal or None (None = N/A), with the reason when N/A."""
    status = (row.get("http_status") or "").strip()
    tin, tout = (row.get("tokens_prompt") or "").strip(), (row.get("tokens_completion") or "").strip()
    has_usage = tin != "" and tout != ""
    out = {"input_tokens": int(tin) if has_usage else None,
           "output_tokens": int(tout) if has_usage else None,
           "has_usage": has_usage, "cost": None, "na_reason": ""}
    if status in ACCESS_REFUSAL_STATUSES and not has_usage:
        out.update(kind="access_failure", cost=Decimal(0))      # refused before any answer
        return out
    if status == "" and not has_usage:
        out.update(kind="network_error", na_reason="network error, no status and no counter")
        return out
    out["kind"] = "answered"
    model = row["model_requested"]
    price = prices.get(model)
    if not has_usage:
        out["na_reason"] = "token counter missing"
    elif row.get("model_returned") and row["model_returned"] != model:
        out["na_reason"] = f"model_returned {row['model_returned']} differs from the priced model"
    elif price is None or price["input"] is None or price["output"] is None:
        out["na_reason"] = "no dated price for the exact same model"
    else:
        out["cost"] = (out["input_tokens"] * price["input"] + out["output_tokens"] * price["output"]) / MILLION
    return out


def build_calls(traces, prices):
    """Per-call table: one row per attempt with its cost (Decimal or None). Reused by quorum/routing rows."""
    records = []
    for row in traces.to_dict("records"):
        c = call_cost(row, prices)
        records.append({
            "provider": row["provider"], "model": row["model_requested"], "case_id": row["case_id"],
            "attempt_no": row["attempt_no"], "http_status": row["http_status"], "value": row["value"],
            "trace_verdict": row["verdict"], "cost_native": row["cost_native"], "date_utc": row["date_utc"],
            "nature": row["nature"], "trace_file": row["trace_file"], **c,
        })
    return pd.DataFrame.from_records(records)


def question_verdicts(calls, reference):
    """Per (provider, model, case): last attempt -> value (int or None) and verdict
    correct | incorrect | abstention, compared with reference-td1.csv."""
    last = calls.sort_values("attempt_no").groupby(["provider", "model", "case_id"], as_index=False).last()
    rows = []
    for r in last.to_dict("records"):
        value = int(r["value"]) if str(r["value"]).strip() != "" else None
        ref = reference[r["case_id"]]
        verdict = "abstention" if value is None else ("correct" if value == ref else "incorrect")
        rows.append({"provider": r["provider"], "model": r["model"], "case_id": r["case_id"],
                     "value": value, "reference": ref, "verdict": verdict})
    return pd.DataFrame.from_records(rows)


# ---------------------------------------------------------------------------
# Aggregation helpers (shared by every configuration row)
# ---------------------------------------------------------------------------

def fmt_usd(x):
    if x is None:
        return NA
    text = format(x.normalize(), "f")
    return text if text != "-0" else "0"


def nature_of(calls):
    natures = set(calls["nature"])
    if natures == {"real"}:
        return "real"
    if natures == {"replay"}:
        return "replay"
    return "real + replay"


def cost_block(calls):
    """Counts, tokens and the two cost columns for any set of calls."""
    answered = calls[calls["kind"] == "answered"]
    usage = calls[calls["has_usage"]]
    costed = usage[usage["cost"].notna()]
    complete = calls["cost"].notna().all()
    subtotal = sum(costed["cost"], Decimal(0)) if len(costed) else None
    total = sum(calls["cost"], Decimal(0)) if complete else None
    return {
        "attempts": len(calls),
        "access_failures": int((calls["kind"] == "access_failure").sum()),  # network errors stay in attempts, cost N/A
        "known_usage_attempts": len(usage),
        "costed_attempts": len(costed),
        "input_tokens": int(usage["input_tokens"].sum()) if len(usage) else NA,
        "output_tokens": int(usage["output_tokens"].sum()) if len(usage) else NA,
        "api_equivalent_usd_ex_tax": fmt_usd(total),
        # Known subtotal: sum of the costable calls only, labelled, never projected.
        "known_subtotal_usd_ex_tax": fmt_usd(subtotal if total is None else total),
        "api_equivalent_per_question_usd_ex_tax": fmt_usd(total / N_QUESTIONS) if total is not None else NA,
        "_answered_without_usage": len(answered) - int(answered["has_usage"].sum()),
        "_uncosted_models": sorted(set(calls.loc[calls["cost"].isna(), "model"])),
        "_coverage": f"{len(costed)} of {len(usage)} answered calls with counters costed",
    }


def actual_spend(calls):
    """Real spend: native cost when supplied on every call (methode-cout-en: 'native cost if provided;
    otherwise documented plan/route evidence'). No plan evidence is in the repo, so an empty
    cost_native gives N/A."""
    answered = calls[calls["kind"] == "answered"]
    native = answered["cost_native"].str.strip()
    if len(answered) == 0 and (calls["kind"] == "access_failure").all():
        statuses = ", ".join(sorted(set(calls["http_status"])))
        return "0", f"all {len(calls)} calls refused before any answer (HTTP {statuses}): nothing billed"
    if len(answered) == 0 or (native == "").any():
        missing = int((native == "").sum())
        return NA, (f"cost_native empty on {missing} of {len(answered)} answered calls; "
                    "no dated plan/billing evidence in the repo")
    total = sum((Decimal(v) for v in native), Decimal(0))
    dates = sorted(answered["date_utc"])
    files = ", ".join(sorted(set(answered["trace_file"])))
    evidence = (f"cost_native supplied by the provider on {len(answered)} of {len(answered)} answered calls "
                f"({files}, date_utc {dates[0]} to {dates[-1]})")
    if set(answered["nature"]) == {"replay"}:
        evidence += "; replayed lines: value of the original run, no call made today"
    return fmt_usd(total), evidence


def outcome_counts(verdict_series):
    counts = {v: int((verdict_series == v).sum()) for v in ("correct", "incorrect", "abstention")}
    return counts["correct"], counts["incorrect"], counts["abstention"]


def price_columns(models, prices):
    priced = [prices[m] for m in models if m in prices and prices[m]["input"] is not None]
    if not priced:
        return NA, NA
    dates = "; ".join(sorted({p["price_date"] for p in priced}))
    sources = "; ".join(sorted({f"{p['price_source']} ({p['paid_route']})" for p in priced}))
    return dates, sources


def limitations_for(block, models, prices, calls):
    notes = [block["_coverage"]]
    for m in block["_uncosted_models"]:
        p = prices.get(m)
        why = (f"{p['paid_route']} ({p['price_source']}, {p['price_date']})" if p else "not in the price file")
        notes.append(f"{m}: price N/A, {why}")
    if block["_answered_without_usage"]:
        notes.append(f"{block['_answered_without_usage']} answered calls without token counters")
    if block["api_equivalent_usd_ex_tax"] == NA and block["costed_attempts"]:
        notes.append("known_subtotal covers costed calls only, not the configuration cost, not projected")
    refused = calls[calls["kind"] == "access_failure"]
    if len(refused):
        statuses = ", ".join(f"HTTP {s} x{n}" for s, n in refused["http_status"].value_counts().sort_index().items())
        notes.append(f"access failures at cost 0 ({statuses}), retries counted")
    if "replay" in set(calls["nature"]):
        notes.append("replay lines keep the counters of their original run, not consumption of the day")
    return "; ".join(notes + COMMON_LIMITATIONS)


# ---------------------------------------------------------------------------
# Configuration rows
# ---------------------------------------------------------------------------

def single_model_row(calls, verdicts, model, prices):
    mc = calls[calls["model"] == model]
    mv = verdicts[verdicts["model"] == model]
    assert len(mc), f"no trace line for {model}"
    assert len(mv) == N_QUESTIONS, f"{model}: {len(mv)} questions in the traces, expected {N_QUESTIONS}"
    block = cost_block(mc)
    correct, incorrect, abstentions = outcome_counts(mv["verdict"])
    spend, evidence = actual_spend(mc)
    price_date, price_source = price_columns([model], prices)
    row = {
        "configuration": f"{model} alone", "panel": model, "threshold": "1-of-1",
        "nature": nature_of(mc),
        **{k: v for k, v in block.items() if not k.startswith("_")},
        "actual_spend_usd_ex_tax": spend, "actual_spend_evidence": evidence,
        "correct": correct, "incorrect": incorrect, "abstentions": abstentions,
        "price_date": price_date, "price_source": price_source,
        "trace_file": "; ".join(sorted(set(mc["trace_file"]))),
        "limitations": limitations_for(block, [model], prices, mc),
    }
    return row


def check_row(row):
    assert list(row) == COLUMNS, f"column order mismatch: {list(row)}"
    total = row["correct"] + row["incorrect"] + row["abstentions"]
    assert total == N_QUESTIONS, f"{row['configuration']}: {total} outcomes, expected {N_QUESTIONS}"
    assert row["costed_attempts"] <= row["known_usage_attempts"] <= row["attempts"]
    if row["api_equivalent_usd_ex_tax"] == NA:
        assert row["api_equivalent_per_question_usd_ex_tax"] == NA


def prices_used(models, prices):
    rows = []
    for m in models:
        p = prices.get(m)
        rows.append({
            "model": m,
            "input_price": p["input_text"] if p and p["input"] is not None else NA,
            "output_price": p["output_text"] if p and p["output"] is not None else NA,
            "currency": "USD per million tokens, excl. tax",
            "price_date": p["price_date"] if p else NA,
            "price_source": f"{p['price_source']} ({p['paid_route']})" if p else "not in the price file",
        })
    return pd.DataFrame(rows, columns=["model", "input_price", "output_price", "currency",
                                       "price_date", "price_source"])


def explain_call(calls, prices, model, case):
    """Hand calculation of one call, step by step, for td3/README.md."""
    sel = calls[(calls["model"] == model) & (calls["case_id"] == case) & calls["has_usage"]]
    assert len(sel), f"no answered call with counters for {model} {case}"
    c = sel.sort_values("attempt_no").iloc[-1]
    p = prices[model]
    tin, tout = int(c["input_tokens"]), int(c["output_tokens"])
    assert fmt_usd(c["cost"]) == fmt_usd((tin * p["input"] + tout * p["output"]) / MILLION)
    c = dict(c, input_tokens=tin, output_tokens=tout)
    a, b = tin * p["input"], tout * p["output"]
    print(f"\nHand calculation ({c['trace_file']}, {case}, {model}, attempt {c['attempt_no']}):")
    print(f"  input tokens  = {c['input_tokens']}, input price  = {fmt_usd(p['input'])} USD/M")
    print(f"  output tokens = {c['output_tokens']}, output price = {fmt_usd(p['output'])} USD/M"
          f"  (tokens_reasoning not added)")
    print(f"  prices: {p['paid_route']}, {p['price_date']}, {p['price_source']}")
    print(f"  ({c['input_tokens']} x {fmt_usd(p['input'])} + {c['output_tokens']} x {fmt_usd(p['output'])})"
          f" / 1,000,000 = ({fmt_usd(a)} + {fmt_usd(b)}) / 1,000,000 = {fmt_usd(c['cost'])} USD excl. tax")


# ---------------------------------------------------------------------------
# Part A2: quorums, routing rule, escalation, modified case
# ---------------------------------------------------------------------------

G120, G20, QWEN = "openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"
NORTH, DOTS = "cohere/north-mini-code:free", "dots-studio/dots-3-note-preview:free"
LING = "inclusionai/ling-3.0-flash-sante:free"   # day model
CASES = [f"C{i:02d}" for i in range(1, N_QUESTIONS + 1)]

# Routing rule of TD 2 (TD2/Pair C/TD2_groupC.md), internal-dashboard version.
# Per family: models in order = first model, then the "if unavailable" fallbacks.
# C10 (F2b, one cell only) is a 2-of-3 quorum even for the dashboard, as the rule says.
ROUTING_RULE = {
    "F1 period": (["C01", "C04", "C05", "C06", "C07", "C20"], [NORTH, DOTS, G20]),
    "F2 age at a date": (["C02", "C08", "C09", "C11"], [G120, QWEN]),
    "F2b age at the order": (["C10"], ("quorum", [G20, G120, QWEN], 2)),
    "F3 product list": (["C03", "C12", "C13", "C14"], [NORTH, DOTS, G20]),
    "combinations": (["C15", "C16", "C17", "C18", "C19"], [G20, G120]),
}


def cell_value(verdicts, model, case):
    """Value proposed by a model on a case = value of its last attempt (None if no value)."""
    sel = verdicts[(verdicts["model"] == model) & (verdicts["case_id"] == case)]
    return sel.iloc[0]["value"] if len(sel) else None


def vote(values, k):
    """k-of-n vote: the value given by at least k members, else None (abstention). None does not vote."""
    counts = {}
    for v in values:
        if v is not None:
            counts[v] = counts.get(v, 0) + 1
    winners = [v for v, n in counts.items() if n >= k]
    return winners[0] if winners else None


def judge(value, reference, case):
    return "abstention" if value is None else ("correct" if value == reference[case] else "incorrect")


def select_calls(calls, cells):
    """Every attempt (retries included) of the given (model, case) cells."""
    cells = set(cells)
    mask = [(m, c) in cells for m, c in zip(calls["model"], calls["case_id"])]
    return calls[mask]


def composite_row(name, panel, threshold, calls, cells, outcomes, prices, note=""):
    sub = select_calls(calls, cells)
    block = cost_block(sub)
    outcomes = pd.Series(outcomes)
    correct, incorrect, abstentions = outcome_counts(outcomes)
    spend, evidence = actual_spend(sub)
    price_date, price_source = price_columns(panel, prices)
    limitations = limitations_for(block, panel, prices, sub)
    return {
        "configuration": name, "panel": " + ".join(panel), "threshold": threshold,
        "nature": nature_of(sub),
        **{k: v for k, v in block.items() if not k.startswith("_")},
        "actual_spend_usd_ex_tax": spend, "actual_spend_evidence": evidence,
        "correct": correct, "incorrect": incorrect, "abstentions": abstentions,
        "price_date": price_date, "price_source": price_source,
        "trace_file": "; ".join(sorted(set(sub["trace_file"]))),
        "limitations": (note + "; " if note else "") + limitations,
    }


def quorum_row(name, panel, k, calls, verdicts, reference, prices):
    """k-of-n quorum: every member is called on every question; all its attempts are counted."""
    cells = [(m, c) for c in CASES for m in panel]
    outcomes = [judge(vote([cell_value(verdicts, m, c) for m in panel], k), reference, c) for c in CASES]
    return composite_row(name, panel, f"{k}-of-{len(panel)}", calls, cells, outcomes, prices)


def escalation_row(name, first, second, third, calls, verdicts, reference, prices):
    """Call first and second; same value -> deliver it; otherwise call third and vote 2 of 3."""
    cells, outcomes, escalated = [], [], 0
    for c in CASES:
        cells += [(first, c), (second, c)]
        v1, v2 = cell_value(verdicts, first, c), cell_value(verdicts, second, c)
        if v1 is not None and v1 == v2:
            outcomes.append(judge(v1, reference, c))
        else:
            escalated += 1
            cells.append((third, c))
            outcomes.append(judge(vote([v1, v2, cell_value(verdicts, third, c)], 2), reference, c))
    note = f"third model called on {escalated} of {N_QUESTIONS} questions (disagreement or missing value)"
    return composite_row(name, [first, second, third], "2-of-2, then 2-of-3", calls, cells, outcomes,
                         prices, note)


def routing_row(name, calls, verdicts, reference, prices):
    """TD 2 routing rule. A model that is refused (HTTP 401/404/429 on its last attempt) is unavailable:
    its refused calls are counted, then the next model of the family is called."""
    cells, outcomes, panel = [], {}, []
    for cases, rule in ROUTING_RULE.values():
        models = rule[1] if rule[0] == "quorum" else rule
        panel += [m for m in models if m not in panel]
        for c in cases:
            if rule[0] == "quorum":
                _, members, k = rule
                cells += [(m, c) for m in members]
                outcomes[c] = judge(vote([cell_value(verdicts, m, c) for m in members], k), reference, c)
                continue
            outcomes[c] = "abstention"            # every model of the family unavailable
            for m in rule:
                mc = calls[(calls["model"] == m) & (calls["case_id"] == c)].sort_values("attempt_no")
                cells.append((m, c))
                if len(mc) and mc.iloc[-1]["kind"] == "answered":
                    outcomes[c] = judge(cell_value(verdicts, m, c), reference, c)
                    break
    outcomes = [outcomes[c] for c in CASES]
    note = "rule TD2/Pair C/TD2_groupC.md, internal-dashboard version (first model, fallbacks, C10 quorum)"
    return composite_row(name, panel, "1 model per family (C10: 2-of-3)", calls, cells, outcomes,
                         prices, note)


def withdraw_model(traces, model):
    """Modified case of the day: every question sent to `model` becomes ONE call refused before any
    answer (HTTP 404, no value, no token counter, cost 0)."""
    old = traces[traces["model_requested"] == model]
    assert len(old), f"{model} not in the traces"
    template = old.iloc[0]
    new = []
    for c in CASES:
        r = {col: "" for col in traces.columns}
        r.update(provider=template["provider"], model_requested=model, case_id=c, http_status="404",
                 verdict="not_executed", error="model withdrawn by the provider (modified case of the day)",
                 attempts="1", nature="modified-case", trace_file="TD3/modified-case-en.md")
        r["attempt_no"] = 1
        new.append(r)
    return pd.concat([traces[traces["model_requested"] != model], pd.DataFrame(new)], ignore_index=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--prices", type=Path, default=HERE / "day-prices.csv")
    ap.add_argument("--traces", type=Path, default=ROOT / "TD1" / "traces" / "traces-td1.csv")
    ap.add_argument("--day-traces", type=Path, default=HERE / "traces-day-model.csv")
    ap.add_argument("--reference", type=Path, default=ROOT / "TD1" / "reference-td1.csv")
    ap.add_argument("--out", type=Path, default=HERE / "configuration-table.csv")
    ap.add_argument("--prices-out", type=Path, default=None,
                    help="default: prices-used.csv next to --out")
    ap.add_argument("--withdraw", default=None,
                    help="modified case: model withdrawn (every call HTTP 404), e.g. openai/gpt-oss-120b")
    ap.add_argument("--example", default="openai/gpt-oss-120b:C01",
                    help="MODEL:CASE of the call to explain step by step")
    args = ap.parse_args()

    prices = load_prices(args.prices)
    traces = load_traces(args.traces, args.day_traces)
    if args.withdraw:
        traces = withdraw_model(traces, args.withdraw)
    reference = load_reference(args.reference)
    calls = build_calls(traces, prices)
    verdicts = question_verdicts(calls, reference)

    models = list(dict.fromkeys(traces["model_requested"]))  # trace order: TD 1 models, then day model
    for required in ("openai/gpt-oss-20b", "openai/gpt-oss-120b"):
        assert required in models, f"{required} missing from the traces"
    rows = [single_model_row(calls, verdicts, m, prices) for m in models]
    # Part A2: composite configurations
    rows += [
        quorum_row("Quorum 2-of-3 TD2", [G120, NORTH, QWEN], 2, calls, verdicts, reference, prices),
        quorum_row("Quorum 2-of-3 of the day", [G120, G20, LING], 2, calls, verdicts, reference, prices),
        quorum_row("Quorum 2-of-3 Groq", [G120, G20, QWEN], 2, calls, verdicts, reference, prices),
        quorum_row("Quorum 3-of-5 TD1", [G120, G20, QWEN, NORTH, DOTS], 3, calls, verdicts, reference, prices),
        routing_row("Routing rule TD2", calls, verdicts, reference, prices),
        escalation_row("Escalation 120b + 20b, then ling", G120, G20, LING, calls, verdicts, reference, prices),
        escalation_row("Escalation 120b + 20b, then qwen", G120, G20, QWEN, calls, verdicts, reference, prices),
    ]
    for row in rows:
        check_row(row)

    table = pd.DataFrame(rows, columns=COLUMNS)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.out, index=False, encoding="utf-8", lineterminator="\n")
    prices_out = args.prices_out or args.out.with_name("prices-used.csv")
    prices_used(models, prices).to_csv(prices_out, index=False, encoding="utf-8", lineterminator="\n")
    print(f"wrote {args.out} ({len(table)} rows) and {prices_out}")

    model, case = args.example.rsplit(":", 1)
    if model != args.withdraw:
        explain_call(calls, prices, model, case)


if __name__ == "__main__":
    main()