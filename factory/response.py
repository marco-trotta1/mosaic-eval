"""Complete the exploratory direct-response policies and compare matched prompts."""

import argparse
import json
from pathlib import Path
from statistics import mean

from mosaic.report import costs, write_csv
from .analysis import SPECIALIST, audit, evaluate
from .game import schedule
from .probe import N, SUFFIX, completion, parse, queries
from .report import export


def load(path, *, expected, meta):
    with path.open() as src:
        recorded = json.loads(next(src))
        calls = [json.loads(line) for line in src]
    if not recorded.get("direct") or any(recorded[k] != meta[k] for k in
            ("model", "options", "weights", "think_false", "ollama")):
        raise ValueError("The prompt check uses different settings.")
    for (prompt, schema), row in zip(expected, calls, strict=True):
        if row["prompt"] != prompt or row["constrained"] != schema:
            raise ValueError("The prompt or constraint differs from the schedule.")
        if not (0 < row["output_tokens"] <= meta["options"]["num_predict"] and row["ms"] > 0):
            raise ValueError("Invalid telemetry.")
        row["answer"] = parse(row["raw"])
    return calls


def complete_table(path):
    root = path.parent.parent
    with (root / path.name).open() as src:
        meta = json.loads(next(src))
    original, _ = audit(root / path.name)
    sample = load(root / "direct" / path.name, expected=queries(direct=True), meta=meta)[4:]
    rest = load(path, expected=completion(), meta=meta)
    direct = {s: row["answer"] for s, row in zip(schedule()[-N:], sample, strict=True)}
    matched = {}
    for s, row in zip(schedule()[:-N], rest, strict=True):
        if row["constrained"]:
            matched[s] = row["answer"]
        else:
            direct[s] = row["answer"]
    if set(original) != set(direct) or set(matched) != set(schedule()[-N:]):
        raise ValueError("Incomplete policy or mismatched control.")
    policy_calls = sample + [row for row in rest if not row["constrained"]]
    summary = costs(meta, policy_calls)
    summary.update(compared=sum("?" not in (matched[s], direct[s]) for s in matched),
                   schema_changes=sum("?" not in (matched[s], direct[s]) and matched[s] != direct[s] for s in matched),
                   wording_changes=sum(matched[s] != original[s] for s in matched))
    return direct, summary, costs(meta, rest)


def build(*, logs, out, web):
    policies, usage, extra = {}, [], []
    for path in logs:
        policy, summary, added = complete_table(path)
        policies[summary["model"]] = policy
        usage.append(summary)
        extra.append(added)
    rows, mixes = evaluate(policies)
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "conditions.csv", rows)
    if mixes:
        write_csv(out / "mixtures.csv", mixes)
    write_csv(out / "policy-costs.csv", usage)
    write_csv(out / "additional-costs.csv", extra)
    if web:
        export(policies, web)
        data = json.loads(web.read_text())
        data["prompts"] = {key: prompt + SUFFIX for key, prompt in data["prompts"].items()}
        web.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")

    lines = ["# Factory · response sensitivity", "",
             "**Exploratory analysis.** We chose this check after two models gave fixed answers in the [original study](../report.md).",
             "Keep the same 200 views, two prompts, hardware, weights, sampler, and eight-token cap.",
             "Remove the JSON constraint. Append the following instruction to every prompt.", "",
             "> " + SUFFIX.strip(), "",
             "Use the first 40 [direct answers](../direct/report.md) and collect the other 160.",
             "Score invalid responses as zero production for that worker. Apply the original scoring rules.", "",
             "## Full decision tables", "",
             "Values are percentages of optimal output over all 256 rosters, conditional on the saved responses.",
             "Random reports carry no information about peer skills. Isolated workers see their own skill only.", "",
             "| Model | Accurate % | Random % | Difference (pp) | Isolated % | Invalid / 200 | p50 / p95 ms |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]

    def avg(model, *, size=8, flip=0):
        return mean(r["uniform_rosters"] for r in rows if r["model"] == model
                    and r["group"] == size and r["flip_probability"] == flip)

    for row in usage:
        name = row["model"]
        a, b = avg(name), avg(name, flip=.5)
        lines.append(f"| {name} | {a:.2f} | {b:.2f} | {a-b:+.2f} | {avg(name, size=1):.2f} "
                     f"| {row['invalid']} | {row['p50_ms']:.0f} / {row['p95_ms']:.0f} |")
    lines += ["", "### Did workers stay in their specialty?", "",
              "Count the primary choices in the direct table. Each of the 200 distinct views counts once.", ""]
    for name, policy in policies.items():
        same = sum(s.specialty == action for s, action in policy.items())
        lines.append(f"* {name} selected the worker's specialty on {same} of 200 views.")
    lines += ["", f"The rule that always uses the worker's specialty scores {avg(SPECIALIST):.2f}%.",
              "The roster averages have no sampling error conditional on these decisions. They do not measure variation across prompts or runs.", "",
              "## Matched checks on 40 views per model", "",
              "The same 40 prompts also run with the new instruction and the JSON constraint.",
              "The wording column changes the instruction while retaining the constraint.",
              "The schema column changes the constraint while retaining the instruction. Count differences only among parseable pairs.", "",
              "| Model | Wording changes / 40 | Schema changes | Comparable schema pairs |",
              "| --- | ---: | ---: | ---: |"]
    for row in usage:
        lines.append("| {model} | {wording_changes} | {schema_changes} | {compared} |".format(**row))
    lines += ["", "Without either the added instruction or the constraint, the [original format check](../probe/report.md) produced no scorable decisions.",
              "This makes a complete comparison across all four conditions impossible.", "",
              "Each model adds 200 physical calls, including the 40 constrained checks. Local API charges are USD 0.",
              "The [policy costs](policy-costs.csv) count the 200 decisions used in the tables, including 40 earlier calls.",
              "Use [additional costs](additional-costs.csv) to count new requests without double counting. Hardware and electricity costs are unknown.", "",
              "[All conditions](conditions.csv)" + (" · [All mixtures](mixtures.csv)" if mixes else "")]
    (out / "report.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--web", type=Path)
    args = parser.parse_args()
    build(logs=args.logs, out=args.out, web=args.web)
