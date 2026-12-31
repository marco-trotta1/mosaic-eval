"""Explore the effect of removing the output schema on the repeated states."""

import argparse
import json
from pathlib import Path
from time import perf_counter
from urllib.request import Request, urlopen

from mosaic.run import OPTIONS
from .game import ROLES, schedule
from .run import SCHEMA

N = 40


SUFFIX = " Reply with only one letter, A or B. Do not explain."


def completion():
    repeated = set(schedule()[-N:])
    for state in schedule()[:-N]:
        yield state.prompt() + SUFFIX, state in repeated


def queries(*, direct):
    for role in ROLES:
        for constrained in (False, True):
            yield f"Return only the letter {role}.", constrained
    for state in schedule()[-N:]:
        suffix = SUFFIX if direct else ""
        yield state.prompt() + suffix, False


def parse(raw):
    stripped = raw.strip()
    for role in ROLES:
        if stripped in (role, json.dumps(role)):
            return role
    return "?"


def probe(*, log: Path, port: int, target: Path, direct: bool, complete: bool = False):
    def api(route, data=None):
        body = None if data is None else json.dumps(data).encode()
        req = Request(f"http://127.0.0.1:{port}/api/{route}", body, {"Content-Type": "application/json"})
        with urlopen(req, timeout=180) as response:
            return json.load(response)

    with log.open() as src:
        meta = json.loads(next(src))
    installed = {i["name"]: i["digest"] for i in api("tags")["models"]}
    if installed.get(meta["model"]) != meta["weights"] or api("version")["version"] != meta["ollama"]:
        raise ValueError("The server or weights changed.")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("x") as dst:
        print(json.dumps(dict(model=meta["model"], weights=meta["weights"], options=OPTIONS, direct=direct,
                              ollama=meta["ollama"], think_false=meta["think_false"])), file=dst)
        for prompt, constrained in (completion() if complete else queries(direct=direct)):
            data = dict(model=meta["model"], options=OPTIONS, stream=False, keep_alive="15m",
                        messages=[dict(role="user", content=prompt)])
            if constrained:
                data["format"] = SCHEMA
            if meta["think_false"]:
                data["think"] = False
            start = perf_counter()
            r = api("chat", data)
            row = dict(prompt=prompt, constrained=constrained, raw=r["message"]["content"],
                       at=r["created_at"], ms=round((perf_counter() - start) * 1000, 3),
                       input_tokens=r["prompt_eval_count"], output_tokens=r["eval_count"],
                       stop=r["done_reason"])
            print(json.dumps(row), file=dst, flush=True)
    print(meta["model"], "complete", flush=True)


def report(*, logs, out):
    from .analysis import audit
    from mosaic.report import costs, write_csv
    rows = []
    variants = set()
    for log in logs:
        with log.open() as src:
            meta = json.loads(next(src))
            calls = [json.loads(line) for line in src]
        primary = log.parent.parent / log.name
        with primary.open() as src:
            reference = json.loads(next(src))
        if any(meta[k] != reference[k] for k in ("model", "weights", "options", "ollama", "think_false")):
            raise ValueError("Inconsistent probe settings.")
        direct = meta.get("direct", False)
        variants.add(direct)
        if len(variants) != 1:
            raise ValueError("Separate the two prompt variants.")
        for (prompt, constrained), call in zip(queries(direct=direct), calls, strict=True):
            if call["prompt"] != prompt or call["constrained"] != constrained:
                raise ValueError("Unexpected probe schedule.")
            call["answer"] = parse(call["raw"])
        table, _ = audit(primary)
        answers = [r["answer"] for r in calls[4:]]
        changes = sum(a != "?" and a != table[s] for s, a in zip(schedule()[-N:], answers, strict=True))
        summary = costs(reference, calls)
        rows.append(dict(**summary, controls="".join(r["answer"] for r in calls[:4]),
                         a=answers.count("A"), b=answers.count("B"), other=answers.count("?"), changed=changes))
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "probe.csv", rows)
    treatment = ("Append this instruction to the same prompts. “Reply with only one letter, A or B. Do not explain.”"
                 if direct else "Use the original prompts verbatim.")
    lines = ["# Output format check", "",
             "This exploratory check follows the Factory results. It does not replace the original decisions.",
             "Each model receives the same 40 prompts selected for repeat checks. This time the runner removes the JSON constraint.",
             treatment, "Keep the eight-token cap, the model weights, and the other options.",
             "Accept only a single A or B, with optional JSON quotes and surrounding whitespace.",
             "Changed counts differences among parseable letters. A blank cell means that no decision was comparable.", "",
             "First, four control calls ask for A and B, each without and then with the constraint.",
             "The expected control string is AABB. A question mark denotes an unparseable reply.", "",
             "| Model | Controls | A | B | Other | Changed | p50 / p95 ms | Total s |",
             "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for row in rows:
        if row["other"] == N:
            row["changed"] = ""
        lines.append("| {model} | {controls} | {a} | {b} | {other} | {changed} | {p50_ms:.0f} / {p95_ms:.0f} | {request_seconds:.1f} |".format(**row))
    lines += ["", "Each row includes 44 physical requests and USD 0 in local API charges.",
              "Hardware and electricity costs are unknown. See [probe.csv](probe.csv) for token totals.",
              "The sample measures sensitivity to formatting. It cannot characterize unrestricted reasoning."]
    (out / "report.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", type=Path, nargs="+")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--collect-port", type=int)
    parser.add_argument("--direct", action="store_true")
    parser.add_argument("--complete", action="store_true")
    args = parser.parse_args()
    if args.complete and not (args.collect_port and args.direct):
        parser.error("Use --complete only with --collect-port and --direct.")
    if args.collect_port:
        for log in args.logs:
            probe(log=log, target=args.out / log.name, port=args.collect_port, direct=args.direct, complete=args.complete)
    else:
        report(logs=args.logs, out=args.out)
