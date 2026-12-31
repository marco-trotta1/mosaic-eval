"""Collect and audit the paired Book confirmation."""

import argparse
import json
from math import comb
from pathlib import Path
from time import perf_counter
from urllib.request import Request, urlopen

import numpy as np

from .report import costs, interval, write_csv
from .run import FORMAT, OPTIONS, source_id
from .tasks import Task, act_prompt, credit, generate, guidance, send_prompt

SEEDS = tuple(range(92001, 92033))
PILOT = Path("results/gemma.jsonl")


def header():
    with PILOT.open() as src:
        pilot = json.loads(next(src))
    if pilot["source"] != source_id() or pilot["format"] != FORMAT or pilot["options"] != OPTIONS:
        raise ValueError("The pilot settings changed.")
    return {**pilot, "seeds": list(SEEDS), "study": "book-confirmation"}


def trial(seed, ask):
    world = generate(task=Task.BOOK, seed=seed)
    live = "".join(ask(send_prompt(world, worker=i)) for i in range(8))
    boards = {"live": live, "guided": guidance(world, size=8)}
    result = {}
    for name in (list(boards) if seed % 2 else reversed(boards)):
        actions = "".join(ask(act_prompt(world, worker=i, board=boards[name])) for i in range(8))
        result[name] = actions
    return dict(seed=seed, proposed=live, plan=boards["guided"], live=result["live"],
                guided=result["guided"], live_units=sum(credit(world, actions=result["live"])),
                guided_units=sum(credit(world, actions=result["guided"])))


def decision(row):
    try:
        value = json.loads(row["raw"])
    except json.JSONDecodeError:
        value = None
    return value if value in FORMAT["enum"] else "?"


def collect(path, *, port):
    def api(route, data=None):
        payload = json.dumps(data).encode() if data else None
        req = Request(f"http://127.0.0.1:{port}/api/{route}", payload, {"Content-Type": "application/json"})
        with urlopen(req, timeout=180) as response:
            return json.load(response)

    meta = header()
    installed = {i["name"]: i["digest"] for i in api("tags")["models"]}
    if installed.get(meta["model"]) != meta["weights"] or api("version")["version"] != meta["ollama"]:
        raise SystemExit("The weights or Ollama version differ from the pilot.")
    path.parent.mkdir(parents=True, exist_ok=True)
    saved = []
    if path.exists():
        with path.open() as src:
            if json.loads(next(src)) != meta:
                raise ValueError("The settings changed.")
            saved = [json.loads(line) for line in src]
    else:
        path.write_text(json.dumps(meta) + "\n")

    with path.open("a") as dst:
        previous = iter(saved)

        def ask(prompt):
            row = next(previous, None)
            if row is not None:
                if prompt != row["prompt"]:
                    raise ValueError("A saved prompt differs from the schedule.")
                return decision(row)
            start = perf_counter()
            r = api("chat", dict(model=meta["model"], stream=False, format=FORMAT, options=OPTIONS,
                                 messages=[dict(role="user", content=prompt)], keep_alive="15m"))
            row = dict(prompt=prompt, raw=r["message"]["content"], at=r["created_at"],
                       ms=round((perf_counter() - start) * 1000, 3), input_tokens=r["prompt_eval_count"],
                       output_tokens=r["eval_count"], server_ns=r["total_duration"],
                       load_ns=r["load_duration"], stop=r["done_reason"])
            print(json.dumps(row), file=dst, flush=True)
            return decision(row)

        for seed in SEEDS:
            trial(seed, ask)
            print(seed, "complete", flush=True)


def sign_test(*, wins, losses):
    n = wins + losses
    return min(1, 2 * sum(comb(n, k) for k in range(min(wins, losses) + 1)) / 2**n)


def figure(trials, out):
    from mosaic.plots import GOLD, GRAY, GRID, INK, TEAL, Line2D, page, plt

    ordered = sorted(trials, key=lambda t: (t["live_units"], t["guided_units"], t["seed"]))
    fig, axes = page(title="What changes when Gemma gets a feasible plan?",
                     subtitle="Book   /   Eight workers per roster   /   Each column shows the same roster under two conditions",
                     height=5.6, columns=1)
    ax = axes[0]
    fig.subplots_adjust(left=.072, right=.96, bottom=.20, top=.76)
    ax.set_xticks(range(len(ordered)), [str(r["seed"])[-2:] for r in ordered], fontsize=9)
    ax.set_xlabel("Roster ID within the 32 new seeds", color=GRAY, labelpad=9)
    ax.set_yticks(range(9))
    ax.set_ylabel("Successful bookings", color=GRAY, labelpad=10)
    ax.set_xlim(-.8, len(ordered)-.2)
    ax.set_ylim(-.4, 8.4)
    ax.grid(axis="y", color=GRID)
    for i, trial_row in enumerate(ordered):
        a, b = trial_row["live_units"], trial_row["guided_units"]
        ax.plot([i,i], [a,b], color="#8AA5A7", lw=2)
        ax.scatter(i, b, c=TEAL, s=100, marker="s", zorder=3)
        ax.scatter(i, a, c=GOLD, s=49, marker="o", edgecolors="white", zorder=4)
    fig.legend(handles=[Line2D([], [], ls="", marker=mark, color=c, label=label, markersize=9)
                        for mark, c, label in [("o", GOLD, "Worker proposals"), ("s", TEAL, "Supplied plan")]],
               loc="lower center", frameon=False, ncol=2, labelcolor=INK, fontsize=11)
    fig.savefig(out / "booking.png", dpi=165)
    plt.close(fig)


def report(path, *, out):
    with path.open() as src:
        meta = json.loads(next(src))
        rows = [json.loads(line) for line in src]
    if meta != header() or len(rows) != 24 * len(SEEDS):
        raise ValueError("The confirmation log is incomplete or incompatible.")
    calls = iter(rows)

    def read(prompt):
        row = next(calls)
        if row["prompt"] != prompt or not (0 < row["output_tokens"] <= OPTIONS["num_predict"]
                and 0 < row["input_tokens"] <= OPTIONS["num_ctx"] and row["ms"] > 0):
            raise ValueError("The prompt or telemetry failed validation.")
        row["answer"] = decision(row)
        return row["answer"]

    trials = [trial(s, read) for s in SEEDS]
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "trials.csv", trials)
    usage = costs(meta, rows)
    write_csv(out / "costs.csv", [usage])
    draws = np.random.default_rng(8102).integers(len(SEEDS), size=(10000, len(SEEDS)))
    live = np.array([r["live_units"] for r in trials]) * 12.5
    guided = np.array([r["guided_units"] for r in trials]) * 12.5
    gap = guided - live
    wins, losses = int(sum(gap > 0)), int(sum(gap < 0))
    p = sign_test(wins=wins, losses=losses)
    result = "meets" if p < .05 and gap.mean() > 0 else "does not meet"
    lines = ["# Book confirmation · Gemma 3 12B", "",
             "The [plan](../../docs/replication.md) specifies 32 new rosters with eight workers each.",
             "The pilot determines the hypothesis. No pilot observation enters these estimates.", "",
             "| Condition | Mean | Paired bootstrap 95% interval |",
             "| --- | ---: | ---: |"]
    for label, values, unit in [("Live", live, "%"), ("Guided", guided, "%"), ("Guided minus live", gap, " pp")]:
        avg, lo, hi = interval(values, draws=draws)
        lines.append(f"| {label} | {avg:.2f}{unit} | [{lo:.2f}, {hi:.2f}]{unit} |")
    figure(trials, out)
    lines += ["", "![Paired bookings on every roster](booking.png)", "", f"Guidance wins on {wins} seeds, ties on {len(SEEDS)-wins-losses}, and loses on {losses}.",
              f"The two-sided exact sign test gives p = {p:.6g}. The result {result} the positive replication rule.",
              "The planner sees all private cards. This tests a supplied plan within one game and one model.", "",
              "{requests} requests · {invalid} invalid replies · {input_tokens:,} input tokens · {output_tokens:,} output tokens".format(**usage),
              "", "Median {p50_ms:.0f} ms · p95 {p95_ms:.0f} ms · {request_seconds:.1f} seconds total · USD 0 in local API fees.".format(**usage),
              "Hardware and electricity costs are unknown.", "", "[Seed scores](trials.csv) · [Raw replies](gemma.jsonl)"]
    (out / "report.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    args = parser.add_mutually_exclusive_group(required=True)
    args.add_argument("--collect-port", type=int)
    args.add_argument("--out", type=Path)
    config = parser.parse_args()
    if config.out:
        report(config.path, out=config.out)
    else:
        collect(config.path, port=config.collect_port)
