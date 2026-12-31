"""Rebuild the paired estimates, tables, and figures from complete JSONL logs."""

import argparse
import csv
import json
import platform
from dataclasses import asdict
from itertools import combinations
from pathlib import Path

import matplotlib
import numpy as np

from .audit import Trial, independent, replay
from .tasks import LETTERS, SIZES, Channel, Task, generate


def write_csv(path: Path, rows: list[dict]):
    with path.open("w", newline="") as dst:
        writer = csv.DictWriter(dst, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def interval(values, *, draws):
    means = np.asarray(values)[draws].mean(axis=1)
    low, high = np.percentile(means, [2.5, 97.5])
    return tuple(round(float(x), 6) for x in (np.mean(values), low, high))


def estimates(trials: list[Trial], *, seeds: list[int]):
    draws = np.random.default_rng(8102).integers(len(seeds), size=(10000, len(seeds)))
    lookup = {(t.model, t.task, t.size, t.channel, t.seed): t for t in trials}
    if len(lookup) != len(trials):
        raise ValueError("Duplicate trial keys.")
    stats = {}
    for model in dict.fromkeys(t.model for t in trials):
        for label in ["all", *Task]:
            tasks = list(Task) if label == "all" else [label]
            effects = {}
            for size in SIZES:
                def add(name, values):
                    stats[model, label, size, name] = interval(values, draws=draws)

                def per_seed(channel, value):
                    return np.array([np.mean([value(lookup[model, t, size, channel, s])
                                              for t in tasks]) for s in seeds])

                silent = per_seed(Channel.SILENT, lambda r: r.units / size)
                add("silent_pct", 100 * silent)
                if model == "Independent rule":
                    continue
                live = per_seed(Channel.LIVE, lambda r: r.units / size)
                guided = per_seed(Channel.GUIDED, lambda r: r.units / size)
                effects[size] = 100 * (live - silent)
                add("live_pct", 100 * live)
                add("units", size * live)
                add("guided_pct", 100 * guided)
                add("peer_pp", effects[size])
                add("tokens_per_worker", per_seed(Channel.LIVE, lambda r: r.tokens / size))
                if label == Task.MEET:
                    add("individual_pct", 100 * per_seed(Channel.LIVE, lambda r: r.individual / size))
                if label in (Task.RELAY, Task.MEET):
                    add("report_pct", 100 * per_seed(Channel.LIVE, lambda r: sum(
                        a == b for a, b in zip(r.sent, r.guide, strict=True)) / size))
            if effects:
                stats[model, label, 8, "pp_per_doubling_2_to_8"] = interval(
                    (effects[8] - effects[2]) / 2, draws=draws)
    return stats


def compare(trials, *, seeds, models):
    pairs = list(combinations(models, 2))
    if not pairs:
        return []
    draws = np.random.default_rng(8102).integers(len(seeds), size=(10000, len(seeds)))
    tail = 2.5 / len(pairs)
    effects = {}
    for model in models:
        effects[model] = np.array([
            sum((1 if t.channel == Channel.LIVE else -1) * t.units for t in trials
                if t.model == model and t.seed == seed and t.size == 8 and t.channel != Channel.GUIDED)
            * 100 / (8 * len(Task)) for seed in seeds])
    rows = []
    for first, second in pairs:
        gap = effects[first] - effects[second]
        lo, hi = np.percentile(gap[draws].mean(axis=1), [tail, 100 - tail])
        rows.append(f"| {first} | {second} | {gap.mean():+.1f} | [{lo:.1f}, {hi:.1f}] |")
    return rows


def costs(meta: dict, calls: list[dict]) -> dict:
    ms = [r["ms"] for r in calls]
    return dict(model=meta["model"], ollama=meta["ollama"], quantization=meta["quantization"],
                requests=len(calls), invalid=sum(r["answer"] == "?" for r in calls),
                input_tokens=sum(r["input_tokens"] for r in calls),
                output_tokens=sum(r["output_tokens"] for r in calls),
                p50_ms=round(float(np.median(ms)), 2), p95_ms=round(float(np.percentile(ms, 95)), 2),
                request_seconds=round(sum(ms) / 1000, 3), local_api_usd=0)


def fmt(values, *, signed=False):
    mean, lo, hi = values
    point = f"{mean:+.1f}" if signed else f"{mean:.1f}"
    return f"{point} [{lo:.1f}, {hi:.1f}]"


def tables(*, stats, usage, trials, seeds):
    lines = [
        "# Results by team size", "",
        f"Each estimate uses {len(seeds)} seeds. Brackets show 95% paired bootstrap intervals.",
        "The task average weights Relay, Meet, and Book equally. The largest possible output equals the team size.",
        "Read the [protocol](../docs/protocol.md) for the controls and scoring rules.", "",
        "## Team production", "",
        "| Model | Copies | Units | Live % | Silent % | Guided % | Peer effect (pp) | Tokens per worker |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    models = [c["model"] for c in usage]
    for model in models:
        for size in SIZES:
            def cell(name):
                return fmt(stats[model, "all", size, name], signed=name == "peer_pp")
            units = stats[model, "all", size, "units"]
            lines.append(f"| {model} | {size} | {units[0]:.2f} [{units[1]:.2f}, {units[2]:.2f}] "
                         f"| {cell('live_pct')} | {cell('silent_pct')} | {cell('guided_pct')} "
                         f"| {cell('peer_pp')} | {cell('tokens_per_worker')} |")
    lines += ["", "## Change in the peer effect", "",
              "Each entry gives the change in percentage points per doubling from two to eight copies.",
              "A positive sign means that the live advantage over silence grew.", "",
              "| Model | All games | Relay | Meet | Book |", "| --- | ---: | ---: | ---: | ---: |"]
    for model in models:
        cells = [fmt(stats[model, task, 8, "pp_per_doubling_2_to_8"], signed=True)
                 for task in ["all", *Task]]
        lines.append(f"| {model} | " + " | ".join(cells) + " |")
    if len(models) > 1:
        lines += ["", "## Do the models differ?", "",
                  "Subtract the second model's eight-copy peer effect from the first in each seed.",
                  "These exploratory bootstrap intervals use a Bonferroni adjustment across all model pairs for 95% family coverage.",
                  "Intervals that include zero do not resolve the order. Small samples can limit coverage.", "",
                  "| First model | Second model | Gap (pp) | Adjusted interval (pp) |",
                  "| --- | --- | ---: | ---: |", *compare(trials, seeds=seeds, models=models)]
    lines += ["", "## Eight copies by game", "",
              "The independent rule solves the local card and acts as if it were alone. It takes the first eligible slot in Book.",
              "Each game also has a verified full-information solution worth 100%.", "",
              "| Game | Model | Live % | Silent % | Guided % | Peer effect (pp) |",
              "| --- | --- | ---: | ---: | ---: | ---: |"]
    for task in Task:
        for model in models:
            cells = [fmt(stats[model, task, 8, k], signed=k == "peer_pp")
                     for k in ("live_pct", "silent_pct", "guided_pct", "peer_pp")]
            lines.append(f"| {task.title()} | {model} | " + " | ".join(cells) + " |")
        rule = fmt(stats["Independent rule", task, 8, "silent_pct"])
        lines.append(f"| {task.title()} | Independent rule | | {rule} | | |")
    lines += ["", "## Where errors enter", "",
              "The first two columns measure private reports before communication. Meet counts individual choices before the unanimity rule.",
              "Book counts workers with invalid actions separately from workers who collide in eligible slots.",
              f"Each count uses {8 * len(seeds)} workers per game in the live eight-copy condition.", "",
              "| Model | Relay report % | Meet report % | Meet individual % | Book invalid | Book collisions |",
              "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for model in models:
        book = [t for t in trials if t.model == model and t.size == 8 and
                t.task == Task.BOOK and t.channel == Channel.LIVE]
        invalid = sum(a not in generate(task=t.task, seed=t.seed).cards[i]
                      for t in book for i, a in enumerate(t.actions))
        collisions = sum(8 - t.units for t in book) - invalid
        lines.append(f"| {model} | {fmt(stats[model, Task.RELAY, 8, 'report_pct'])} "
                     f"| {fmt(stats[model, Task.MEET, 8, 'report_pct'])} "
                     f"| {fmt(stats[model, Task.MEET, 8, 'individual_pct'])} | {invalid} | {collisions} |")
    lines += ["", "### First-round letter counts", "",
              "Each row counts the eight private reports per seed. The reference row counts the correct reports.",
              "A narrow range of letters can expose an error before coordination starts.", "",
              "| Game | Source | " + " | ".join(LETTERS + "?") + " |",
              "| --- | --- |" + " ---: |" * 9]
    for task in (Task.RELAY, Task.MEET):
        for model in ["Reference", *models]:
            data = [t for t in trials if t.task == task and t.size == 8 and t.channel == Channel.LIVE
                    and t.model == (models[0] if model == "Reference" else model)]
            text = "".join(t.guide if model == "Reference" else t.sent for t in data)
            counts = " | ".join(str(text.count(x)) for x in LETTERS + "?")
            lines.append(f"| {task.title()} | {model} | {counts} |")
    lines += ["", "## Physical requests", "",
              "The runner caches identical prompts. These totals count each request once across all conditions.",
              "Latency includes loading time. The local API cost excludes hardware and electricity.", "",
              "| Model | Calls | Invalid replies | Input tokens | Output tokens | p50 / p95 ms | Total s | API USD |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for row in usage:
        lines.append("| {model} | {requests:,} | {invalid} | {input_tokens:,} | {output_tokens:,} "
                     "| {p50_ms:.0f} / {p95_ms:.0f} | {request_seconds:.1f} | {local_api_usd} |".format(**row))
    return "\n".join(lines) + "\n"


def report(*, logs: list[Path], out: Path):
    from .plots import plots

    trials, usage, seeds = [], [], []
    for path in logs:
        meta, calls, rows = replay(path)
        if seeds and seeds != meta["seeds"]:
            raise ValueError("Use the same ordered seeds in all logs.")
        seeds = meta["seeds"]
        trials.extend(rows)
        usage.append(costs(meta, calls))
    for seed in seeds:
        for task in Task:
            world = generate(task=task, seed=seed)
            trials.extend(independent(world, size=m) for m in SIZES)
    stats = estimates(trials, seeds=seeds)
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "trials.csv", [asdict(t) for t in trials])
    write_csv(out / "costs.csv", usage)
    write_csv(out / "estimates.csv", [
        dict(model=m, task=t, size=s, metric=k, estimate=v[0], low=v[1], high=v[2])
        for (m, t, s, k), v in stats.items()])
    (out / "report.md").write_text(tables(stats=stats, usage=usage, trials=trials, seeds=seeds))
    plots(stats=stats, models=[u["model"] for u in usage], n=len(seeds), out=out)
    print(json.dumps(usage, indent=2))
    print("Report versions", platform.python_version(), np.__version__, matplotlib.__version__)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    report(logs=args.logs, out=args.out)
