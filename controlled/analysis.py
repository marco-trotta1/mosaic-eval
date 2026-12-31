"""Compare all models on paired seeds. Keep workers and boards in the same seed."""

import csv
from dataclasses import dataclass
from decimal import Decimal
from itertools import combinations, product
from pathlib import Path
from statistics import mean

import numpy as np

from frontier.protocol import LOCAL
from frontier.run import Log
from mosaic.audit import Trial, independent
from mosaic.report import estimates, interval
from mosaic.tasks import Channel, SEEDS, SIZES, Task, generate
from . import local, run
from .run import BUDGETS, CONTROLS, HOSTED, PRIMARY, decode

LABELS = {"astra": "GPT-6.3 Astra", "fable": "Claude Fable 5.2", "llama": "Llama 3.2 3B",
          "gemma": "Gemma 3 12B", "qwen": "Qwen3 14B"}
NAMES = tuple(LABELS.values())
SEED_LIST = list(SEEDS)
DRAWS = np.random.default_rng(8102).integers(len(SEEDS), size=(10000, len(SEEDS)))
CONTROL_KEYS = {q.key for q in CONTROLS}


@dataclass(frozen=True)
class Run:
    trials: dict[int | None, list[Trial]]
    costs: list[dict]
    limits: list[dict]


def usage(rows, *, model, phase, basis):
    times = [r["ms"] for r in rows]
    thinking = [r["thinking"] for r in rows]
    return dict(model=model, phase=phase, calls=len(rows),
                input_tokens=sum(r["input_tokens"] for r in rows),
                output_tokens=sum(r["output_tokens"] for r in rows),
                reasoning_tokens=sum(thinking), reasoning_nonzero=sum(n > 0 for n in thinking),
                reasoning_p95=round(float(np.percentile(thinking, 95)), 2) if rows else "",
                over_256=sum(n > PRIMARY for n in thinking),
                protocol_invalid=sum(decode(r, budget=None) == "?" for r in rows),
                reconnects=sum(r.get("reconnects", 0) for r in rows),
                retries=sum(r.get("timeouts", 0) for r in rows),
                p50_ms=round(float(np.median(times)), 2) if rows else "",
                p95_ms=round(float(np.percentile(times, 95)), 2) if rows else "",
                usd=round(sum((Decimal(r["usd"]) for r in rows), Decimal(0)), 6), basis=basis)


def read(path: Path) -> Run:
    key = path.stem
    name = LABELS[key]
    settings = local.settings(key) if key in LOCAL else run.settings(key)[0]
    log = Log(path, name=key, client=settings)
    for row in log.rows.values():
        decode(row, budget=None)
        if key == "fable" and row["stop"] == "stop":
            if row["iterations"] != 1 or row["client_turns"] not in (1, 2) or "structured" not in row:
                raise ValueError("The structured Claude reply lacks a single inference record.")
        if key in LOCAL and row["thinking"] != 0:
            raise ValueError("Unexpected local reasoning stream.")
    # The stable display label is the trial key. The header retains the provider model ID.
    log.model = name
    checkpoints = {}
    trials = run.schedule(log, checkpoints=checkpoints)
    primary = checkpoints[PRIMARY] - CONTROL_KEYS
    costs = []
    for phase, keys in (("primary", primary), ("alternate boards", log.used - checkpoints[PRIMARY]),
                        ("controls", CONTROL_KEYS)):
        rows = [log.rows[k] for k in sorted(keys)]
        costs.append(usage(rows, model=name, phase=phase, basis=settings["cost_basis"]))
    limits = []
    for budget in BUDGETS:
        team = [t for t in trials[budget] if t.size == 8]
        means = {c: mean(100*t.units/8 for t in team if t.channel == c) for c in Channel}
        deltas = vector(team)
        effect, low, high = interval(deltas, draws=DRAWS)
        # Messages repeat across three boards. Count them once per task and seed.
        hidden = sum(t.sent.count("?") for t in team if t.channel == Channel.LIVE)
        rejected = {c + "_invalid": sum(t.actions.count("?") for t in team if t.channel == c) for c in Channel}
        limits.append(dict(model=name, budget="all" if budget is None else budget,
                           live_pct=round(means[Channel.LIVE], 6), silent_pct=round(means[Channel.SILENT], 6),
                           guided_pct=round(means[Channel.GUIDED], 6), peer_pp=effect, low=low, high=high,
                           message_invalid=hidden, **rejected))
    return Run(trials, costs, limits)


def vector(team):
    pairs = {(t.seed, t.task, t.channel): t.units for t in team}
    if len(pairs) != len(SEEDS)*len(Task)*len(Channel) or len(team) != len(pairs):
        raise ValueError("Incomplete or duplicate eight-worker observations.")
    return np.array([sum(pairs[s, g, Channel.LIVE] - pairs[s, g, Channel.SILENT]
                         for g in Task) for s in SEEDS]) * (100 / 24)


def paired(teams):
    """Use integer counts for the exact randomization distribution, including ties."""
    signs = np.array(list(product((-1, 1), repeat=len(SEEDS))), dtype=np.int16)
    counts = {name: np.rint(vector(team) * 24/100).astype(np.int16) for name, team in teams.items()}
    pairs = []
    for left, right in combinations(teams, 2):
        diff = counts[left] - counts[right]
        estimate, low, high = interval(diff * (100/24), draws=DRAWS)
        extreme = np.count_nonzero(np.abs(signs @ diff) >= abs(diff.sum()))
        pairs.append(dict(first=left, second=right, gap_pp=estimate, low=low, high=high,
                          wins=int(sum(diff > 0)), ties=int(sum(diff == 0)), losses=int(sum(diff < 0)),
                          p_exact=float(extreme / len(signs))))
    bound = 0
    for remaining, row in zip(range(len(pairs), 0, -1), sorted(pairs, key=lambda r: r["p_exact"]), strict=True):
        bound = min(1, max(bound, row["p_exact"] * remaining))
        row["p_holm"] = bound
    return pairs


def aggregate(runs):
    primary = [t for run_data in runs for t in run_data.trials[PRIMARY]]
    for seed in SEEDS:
        for task in Task:
            world = generate(task=task, seed=seed)
            primary.extend(independent(world, size=size) for size in SIZES)
    stats = estimates(primary, seeds=SEED_LIST)
    teams = {name: [t for t in primary if t.size == 8 and t.model == name] for name in NAMES}
    summary, seed_rows = [], []
    for name, data in zip(NAMES, runs, strict=True):
        effects = vector(teams[name])
        def point(metric, size=8):
            return stats[name, "all", size, metric][0]
        for seed, value in zip(SEEDS, effects, strict=True):
            units = {c + "_units": sum(t.units for t in teams[name] if t.seed == seed and t.channel == c)
                     for c in Channel}
            seed_rows.append(dict(model=name, seed=seed, **units, effect_pp=round(float(value), 6)))
        effect, low, high = stats[name, "all", 8, "peer_pp"]
        cost = data.costs[0]
        summary.append(dict(model=name, solo_pct=point("live_pct", 1), live_pct=point("live_pct"),
                            silent_pct=point("silent_pct"), guided_pct=point("guided_pct"),
                            peer_pp=effect, low=low, high=high, first4=round(float(effects[:4].mean()), 6),
                            last12=round(float(effects[4:].mean()), 6), calls=cost["calls"],
                            p50_ms=cost["p50_ms"], usd=cost["usd"], basis=cost["basis"]))
    return primary, stats, summary, seed_rows, paired(teams)


def previous(primary):
    """Keep the overlap fixed at four seeds for hosted models and 16 for local models."""
    with Path("results/frontier/format.csv").open() as src:
        loose = {r["model"]: float(r["live_first_line"]) for r in csv.DictReader(src) if r["task"] == "all"}
    rows = []
    for key, name in LABELS.items():
        hosted = key in HOSTED
        old_name = name if hosted else local.settings(key)["model"].split("/")[1]
        path = Path("results/frontier/trials.csv" if hosted else "results/trials.csv")
        seeds = SEEDS[:4] if hosted else SEEDS
        with path.open() as src:
            old = {(int(r["seed"]), r["task"], r["channel"]): int(r["units"])
                   for r in csv.DictReader(src) if r["model"] == old_name and r["size"] == "8"}
        new = {(t.seed, t.task, t.channel): t.units for t in primary
               if t.model == name and t.size == 8 and t.seed in seeds}
        if old.keys() != new.keys() or len(old) != len(seeds) * len(Task) * len(Channel):
            raise ValueError("The old and new trials cover different worlds.")

        def live(data):
            return [sum(data[s, g, Channel.LIVE] for g in Task) for s in seeds]

        def effect(data):
            silent = sum(data[s, g, Channel.SILENT] for s in seeds for g in Task)
            return round(100 * (sum(live(data)) - silent) / (24 * len(seeds)), 6)

        diff = np.subtract(live(new), live(old)) * (100 / 24)
        draws = np.random.default_rng(8102).integers(len(seeds), size=(10000, len(seeds)))
        delta, low, high = interval(diff, draws=draws)
        rows.append(dict(model=name, n=len(seeds), possible=24*len(seeds), old_live=sum(live(old)),
                         old_first_line=round(loose[name]*24*len(seeds)/100) if hosted else "",
                         new_live=sum(live(new)), live_change_pp=delta, low=low, high=high,
                         old_peer_pp=effect(old), new_peer_pp=effect(new)))
    return rows


def budget_gaps(runs):
    """Calculate both hosted gaps and the change from the primary gap on identical worlds."""
    rows = []
    for budget in BUDGETS:
        a, b = [[t for t in d.trials[budget] if t.size == 8] for d in runs[:2]]
        diff = vector(a) - vector(b)
        if budget == PRIMARY:
            reference = diff
        gap, low, high = interval(diff, draws=DRAWS)
        change, change_low, change_high = interval(diff - reference, draws=DRAWS)
        rows.append(dict(budget="all" if budget is None else budget, gap_pp=gap, low=low, high=high,
                         change_pp=change, change_low=change_low, change_high=change_high))
    return rows
