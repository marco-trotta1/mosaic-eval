"""Rebuild the comparisons from the saved, independent decisions."""

import argparse
from dataclasses import asdict, replace
from decimal import Decimal
from itertools import combinations
import json
from pathlib import Path
from statistics import mean

import numpy as np

from factory.analysis import LOCAL as OPTIMUM, SPECIALIST, evaluate
from factory.game import FRAMES, State, schedule
from factory.probe import N, SUFFIX
from factory.report import export
from factory.response import complete_table
from mosaic.audit import independent, replay
from mosaic.plots import BLUE, GOLD, GRAY, GRID, INK, TEAL, page, plt
from mosaic.report import estimates, fmt, write_csv
from mosaic.run import collect
from mosaic.tasks import SIZES, Channel, Task, generate
from . import astra, balance, carbon, format_check, subscription
from .protocol import ENDPOINT, LOCAL, MODELS, SEEDS, Query, answer, factory_queries, pilot
from .run import Log

LABELS = {
    MODELS["astra"]: "GPT-6.3 Astra", MODELS["fable"]: "Claude Fable 5.2",
    MODELS["carbon"]: "Gemini 4 Carbon", "llama3.2:3b": "Llama 3.2 3B",
    "gemma3:12b": "Gemma 3 12B", "qwen3:14b": "Qwen3 14B",
}
RESULTS = Path("results")


def usage(model, *, phase, calls, basis):
    times = [r["ms"] for r in calls]
    return dict(model=model, phase=phase, requests=len(calls),
                invalid=sum(r["answer"] == "?" for r in calls),
                input_tokens=sum(r["input_tokens"] for r in calls),
                output_tokens=sum(r["output_tokens"] for r in calls),
                p50_ms=round(float(np.median(times)), 2), p95_ms=round(float(np.percentile(times, 95)), 2),
                usd=round(sum(Decimal(r.get("usd", "0")) for r in calls), 6), basis=basis)


def read(path, *, seeds, revised=None):
    with path.open() as src:
        meta = json.loads(next(src))
    client = None
    if meta["endpoint"] != ENDPOINT:
        client = {"astra": astra.client, "fable": subscription.client, "carbon": carbon.client}[path.stem](meta["client_version"])
    log = Log(path, name=path.stem, client=client)
    log.check_control()
    policies = []
    for wave, states in zip(factory_queries(), (schedule()[:-N], schedule()[-N:]), strict=True):
        log(wave)
        policies.append({s: answer(log.rows[q.key], alphabet=q.alphabet)
                         for q, s in zip(wave, states, strict=True)})
    name = LABELS[log.model]
    trials = [t for seed in seeds for t in pilot(seed, model=name, resolve=log)]
    if log.used != log.rows.keys():
        raise ValueError(f"Unexpected queries in {path}. Check the seed count.")
    if revised is not None and seeds:
        revised[name] = format_check.rescore(trials, responses=log.rows)
    phases = {}
    for row in log.rows.values():
        q = Query(row["block"], row["prompt"])
        phase = "pilot" if row["block"].startswith("seed-") else row["block"]
        phases.setdefault(phase, []).append(dict(row, answer=answer(row, alphabet=q.alphabet)))
    costs = [usage(name, phase=phase, calls=calls, basis=meta.get("cost_basis", "gateway inference"))
             for phase, calls in phases.items()]
    return name, policies, trials, costs


def local_pilot(path, *, seeds):
    meta, calls, trials = replay(path)
    name = LABELS[meta["model"]]
    cache = {r["prompt"]: r for r in calls}
    matched = {}

    def ask(prompt):
        matched[prompt] = cache[prompt]
        return cache[prompt]["answer"]

    list(collect(seeds=seeds, ask=ask))
    return ([replace(t, model=name) for t in trials if t.seed in seeds],
            usage(name, phase="pilot", calls=list(matched.values()), basis="local API"))


def pilot_report(*, trials, revised, seeds, costs, out):
    models = list(dict.fromkeys(t.model for t in trials))
    for seed in seeds:
        for task in Task:
            world = generate(task=task, seed=seed)
            trials.extend(independent(world, size=size) for size in SIZES)
    stats = estimates(trials, seeds=seeds)
    write_csv(out / "trials.csv", [asdict(t) for t in trials])
    write_csv(out / "estimates.csv", [dict(model=m, task=t, size=s, metric=k, estimate=v[0], low=v[1], high=v[2])
                                      for (m, t, s, k), v in stats.items()])
    fig, axes = page(title="What changes when workers see their peers’ messages?",
                     subtitle=f"Eight workers   /   {len(seeds)} shared seeds   /   Percentage of available output   /   Each marker shows a mean",
                     height=2.8+.57*len(models), columns=3)
    fig.subplots_adjust(left=.185, right=.97, bottom=.19, top=.715, wspace=.29)
    for i, (task, ax) in enumerate(zip(Task, axes, strict=True)):
        ax.set_title(task.title(), color=INK, weight="bold", loc="left", pad=12)
        ax.set_xlim(-4, 104)
        ax.set_xticks([0, 25, 50, 75, 100])
        ax.set_ylim(len(models)-.5, -.5)
        ax.set_yticks(range(len(models)), models if i == 0 else [""] * len(models), color=INK)
        ax.grid(axis="x", color=GRID)
        for j, name in enumerate(models):
            silent, live, guided = [stats[name, task, 8, k][0] for k in ("silent_pct", "live_pct", "guided_pct")]
            ax.plot([silent, live], [j, j], color=GRAY, lw=1.8)
            ax.scatter(guided, j, marker="s", s=146, facecolor="none", edgecolor=GOLD, lw=1.7,
                       label="Guided" if not i+j else None, zorder=3)
            ax.scatter(silent, j, s=72, facecolor="white", edgecolor=GRAY, lw=1.8,
                       label="Silent" if not i+j else None, zorder=4)
            ax.scatter(live, j, s=34, color=TEAL, label="Live" if not i+j else None, zorder=5)
    fig.legend(loc="lower center", ncol=3, frameon=False, labelcolor=INK)
    fig.savefig(out / "messages.png", dpi=165)
    plt.close(fig)
    lines = ["## Relay, Meet and Book", "",
             f"Use the first {len(seeds)} pilot seeds, {seeds[0]} through {seeds[-1]}, for all models.",
             "Each game has equal weight. Each comparison pairs the same eight workers.",
             "Brackets give 95% bootstrap intervals across seeds. Small samples can give misleading intervals.",
             "The local server requires JSON. The hosted clients use the same prompts without the constraint.", "",
             "![Output in the three message conditions by game](messages.png)", "",
             "| Model | Solo % | Live % | Silent % | Guided % | Peer effect (pp) | p50 ms | USD |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for name in models:
        cost = next(r for r in costs if r["model"] == name and r["phase"] == "pilot")
        cells = [f"{stats[name, 'all', size, key][0]:.1f}" for size, key in
                 [(1, "live_pct"), (8, "live_pct"), (8, "silent_pct"), (8, "guided_pct")]]
        effect = fmt(stats[name, "all", 8, "peer_pp"], signed=True)
        lines.append(f"| {name} | " + " | ".join(cells) + f" | {effect} | {cost['p50_ms']:.0f} | {cost['usd']:.2f} |")
    lines += ["", "### Peer effects by seed", "",
              "Each cell gives live output minus silent output in percentage points across the three games.",
              "Each seed contributes 24 possible units in each condition. A missed Meet decision can cost eight units.", "",
              "| Model | " + " | ".join(map(str, seeds)) + " |", "| --- |" + " ---: |"*len(seeds)]
    for name in models:
        cells = []
        for seed in seeds:
            pair = [t for t in trials if t.model == name and t.seed == seed and t.size == 8]
            difference = sum(t.units for t in pair if t.channel == Channel.LIVE) - sum(
                t.units for t in pair if t.channel == Channel.SILENT)
            cells.append(f"{100*difference/24:+.1f}")
        lines.append(f"| {name} | " + " | ".join(cells) + " |")
    sensitivity = format_check.compare(trials, revised=revised)
    write_csv(out / "format.csv", sensitivity)
    lines += ["", "### Does formatting change the result?", "",
              "This exploratory check follows inspection of the hosted replies. Only the final action parser changes.",
              "Accept a single first-line letter, optionally in bold or JSON quotes. Ignore text on later lines.",
              "Keep the original private messages and every board. Never infer a decision from an explanation.",
              f"Each condition has {24 * len(seeds)} logical actions across all three games. The counts include cached reuse.",
              "Invalid counts use the strict rule. Both effects compare live with silent.", "",
              "| Model | Live invalid | Silent invalid | Guided invalid | Live strict % | Live first line % | Effect strict (pp) | Effect first line (pp) |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for r in sensitivity:
        if r["task"] == "all":
            lines.append("| {model} | {live_invalid} | {silent_invalid} | {guided_invalid} | "
                         "{live_strict:.1f} | {live_first_line:.1f} | {effect_strict:+.1f} | {effect_first_line:+.1f} |".format(**r))
    lines += ["", "The local logs contain only valid constrained actions. The check leaves those decisions unchanged.",
              "[Format results by game](format.csv)"]
    return lines + ["", "[All estimates](estimates.csv) · [Individual trials](trials.csv)", ""]


def chart(summary, path):
    height = 2.25 + .52 * len(summary)
    fig, (left, right) = page(title="When do accurate reports help?",
                              subtitle="Eight workers   /   Mean of two prompts over all 256 rosters   /   Recorded choices stay fixed",
                              height=height, columns=2)
    fig.subplots_adjust(left=.205, right=.92, bottom=.70 / height, top=1 - 1.58 / height, wspace=.36)
    for ax, title in [(left, "Output as a share of the optimum"), (right, "Accurate minus random (pp)")]:
        ax.set_title(title, color=INK, fontsize=12, loc="left", pad=15, weight="bold")
        ax.set_ylim(len(summary) - .5, -.5)
        ax.set_yticks([])
        ax.grid(axis="x", color=GRID)
    left.set_xlim(-2, 102)
    left.set_xticks(range(0, 101, 25), [f"{i}%" for i in range(0, 101, 25)])
    left.set_yticks(range(len(summary)), [r["model"] for r in summary], color=INK)
    right.axvline(0, color=GRAY, lw=1)
    low = min(0, min(r["effect_pp"] for r in summary))
    high = max(0, max(r["effect_pp"] for r in summary))
    right.set_xlim(low - 1, high + 1)
    for y, r in enumerate(summary):
        accurate, random, effect = r["accurate"], r["random"], r["effect_pp"]
        left.plot([random, accurate], [y, y], color=GRAY, lw=2)
        left.scatter(random, y, s=94, facecolor="white", edgecolor=GOLD, linewidth=2, label="Random" if not y else None)
        left.scatter(accurate, y, s=33, color=TEAL, zorder=4, label="Accurate" if not y else None)
        right.barh(y, effect, height=.36, color=BLUE if y < len(summary)-2 else GRAY)
        right.text(1.02, y, f"{effect:+.2f}", transform=right.get_yaxis_transform(), va="center", color=INK)
        if y == len(summary)-3:
            for ax in (left, right):
                ax.axhline(y+.5, color=GRID, lw=1)
    fig.legend(loc="lower center", ncol=2, frameon=False, labelcolor=INK)
    fig.savefig(path, dpi=165)
    plt.close(fig)


def summarize(policies, repeats, rows):
    def value(name, *, size=8, rate=0, frame=None, data=rows):
        return mean(r["uniform_rosters"] for r in data if r["model"] == name and r["group"] == size
                    and r["flip_probability"] == rate and (frame is None or frame == r["frame"]))

    revised, _ = evaluate({name: policies[name] | sample for name, sample in repeats.items()})
    summary = []
    for name in [*policies, SPECIALIST, OPTIMUM]:
        accurate, random = value(name), value(name, rate=.5)
        row = dict(model=name, accurate=accurate, random=random, effect_pp=accurate-random,
                   isolated=value(name, size=1), gain_pp=accurate-value(name, size=1),
                   noise_loss_pp=value(name, size=1)-random, vs_specialist_pp=accurate-value(SPECIALIST))
        for frame in FRAMES:
            row[frame] = value(name, frame=frame) - value(name, rate=.5, frame=frame)
        row.update(specialty="", asymmetric="", changed="", replaced_pp="")
        if name in policies:
            policy = policies[name]
            row["specialty"] = sum(s.specialty == a for s, a in policy.items())
            row["asymmetric"] = sum({a, policy[State(s.frame, "B", s.size, s.same, s.rank)]} != set("AB")
                                    for s, a in policy.items() if s.specialty == "A")
        if name in repeats:
            row["changed"] = sum(policies[name][s] != a for s, a in repeats[name].items())
            row["replaced_pp"] = value(name, data=revised) - value(name, rate=.5, data=revised)
        summary.append({k: round(v, 8) if isinstance(v, float) else v for k, v in row.items()})
    return summary


def build(*, logs, out, web, seeds=()):
    policies, repeats, costs, trials, revised = {}, {}, [], [], {}
    for path in logs:
        name, (policy, sample), records, usage_rows = read(path, seeds=seeds, revised=revised)
        if name in policies:
            raise ValueError("Use one log per model.")
        policies[name], repeats[name] = policy, sample
        trials.extend(records)
        costs.extend(usage_rows)
    for short in LOCAL:
        path = RESULTS / "factory/instruction" / f"{short}.jsonl"
        policy, cost, _ = complete_table(path)
        name = LABELS[cost["model"]]
        policies[name] = policy
        fields = ["requests", "invalid", "input_tokens", "output_tokens", "p50_ms", "p95_ms"]
        costs.append(dict(model=name, phase="factory", **{k: cost[k] for k in fields}, usd=0, basis="local API"))
        if seeds:
            matched, usage_row = local_pilot(RESULTS / path.name, seeds=seeds)
            trials.extend(matched)
            costs.append(usage_row)
    rows, mixtures = evaluate(policies)
    summary = summarize(policies, repeats, rows)
    out.mkdir(exist_ok=True, parents=True)
    write_csv(out / "conditions.csv", rows)
    write_csv(out / "mixtures.csv", mixtures)
    write_csv(out / "costs.csv", costs)
    write_csv(out / "summary.csv", summary)
    chart(summary, out / "reports.png")
    counts = balance.breakdown(policies)
    write_csv(out / "balance.csv", counts)
    balance.plot(counts, summary=summary, path=out / "balance.png")
    if web:
        local_tags = {LABELS[k]: k for k in LABELS if k not in MODELS.values()}
        export({local_tags.get(name, name): table for name, table in policies.items()}, web)
        data = json.loads(web.read_text())
        data["prompts"] = {k: p + SUFFIX for k, p in data["prompts"].items()}
        web.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")
    lines = [
        "# Hosted and local models in Factory", "",
        "Eight workers choose jobs. How much does accurate information about the other workers help?",
        "Each entry gives the mean percentage of optimal output across 256 rosters and two prompt frames.",
        "Random reports preserve a worker’s own specialty. The effect subtracts random from accurate at full visibility.",
        "Isolated workers see only their own skill. The team still has eight workers.", "",
        "[Method and limits](../../docs/frontier.md) · [Replay](https://marco-trotta1.github.io/mosaic-eval/) · [Recorded decisions](./) · [All costs](costs.csv)", "",
        "![Output and effect of accurate reports](reports.png)", "",
        "| Policy | Accurate % | Random % | Effect (pp) | Isolated % | p50 ms | USD |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    primary = {c["model"]: c for c in costs if c["phase"] == "factory"}
    for r in summary:
        c = primary.get(r["model"])
        price = f"{c['p50_ms']:.0f} | {c['usd']:.2f}" if c else " | "
        lines.append("| {model} | {accurate:.2f} | {random:.2f} | {effect_pp:+.2f} | {isolated:.2f} | ".format(**r)
                     + price + " |")
    lines += ["", "Each model contributes 200 primary calls. The controls and the repeat checks have separate rows in the cost file.",
              "Hosted subscription rows show list-price equivalents. Actual subscription charges are unknown.",
              "Local rows show API charges only. The prompts match, but the clients and reasoning budgets differ.",
              "The two rules use no model calls. The specialist always chooses the stronger job.",
              "The group optimum maximizes output within the visible group.", "",
              "## Does a large effect mean better coordination?", "",
              "The accurate-minus-random effect has two parts. The first measures the gain from accurate reports over isolation.",
              "The second measures the loss when random reports replace isolation. A large loss can inflate the main effect.",
              "Isolation also changes the group size in the prompt. It preserves the eight-person workload.", "",
              "| Policy | Gain over isolation (pp) | Loss from random reports (pp) | Sum (pp) |",
              "| --- | ---: | ---: | ---: |"]
    for r in summary:
        lines.append("| {model} | {gain_pp:+.2f} | {noise_loss_pp:+.2f} | {effect_pp:+.2f} |".format(**r))
    lines += ["", "The table rounds each contrast separately. The sum uses unrounded values.", "",
              "## Does the effect survive a change in wording or a second answer?", "",
              "| Model | Formula (pp) | Example (pp) | Specialty / 200 | Invalid / 200 | Label failures / 100 | Changes / 40 | Replaced (pp) |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for r in summary:
        if r["model"] not in primary:
            continue
        replaced = f"{r['replaced_pp']:+.2f}" if r["changed"] != "" else ""
        invalid = primary[r["model"]]["invalid"]
        lines.append("| {model} | {formula:+.2f} | {example:+.2f} | {specialty} | ".format(**r)
                     + f"{invalid} | {r['asymmetric']} | {r['changed']} | {replaced} |")
    lines += ["", "A label failure occurs when swapping A and B fails to reverse the choice. Invalid pairs also fail.",
              "Changes count disagreements on the 40 repeated views. Replaced gives the effect after substituting only those second decisions.",
              "The original direct local runs do not contain repeat calls in this format. Those cells stay blank.",
              "These are exact finite averages for the saved policies. The 256 rosters share decisions and cannot measure sampling uncertainty across runs.", "",
              "## Does the team cover both jobs?", "",
              "Each column fixes the number of A specialists. The other workers specialize in B.",
              "The middle column represents 70 rosters. Each end represents only one.",
              "The overall score weights each roster equally.", "",
              "![Output by number of A specialists](balance.png)", "",
              "[Switches, production totals and scores by frame](balance.csv)", "",
              "## Mixed teams", "",
              "Split the seats evenly. Average across all 70 assignments, both frames and all rosters with accurate reports.",
              "The difference compares the mixture with the higher score of its two homogeneous teams.", "",
              "| First model | Second model | Mixed % | Difference (pp) |", "| --- | --- | ---: | ---: |"]
    accurate = {r["model"]: r["accurate"] for r in summary}
    for first, second in combinations(policies, 2):
        result = mean(r["score"] for r in mixtures if r["left"] == first and r["right"] == second)
        gap = result - max(accurate[first], accurate[second])
        lines.append(f"| {first} | {second} | {result:.2f} | {gap:+.2f} |")
    lines += ["", "[Summary](summary.csv) · [All visibility and noise conditions](conditions.csv) · [All seat assignments](mixtures.csv)", ""]
    if seeds:
        lines.extend(pilot_report(trials=trials, revised=revised, seeds=seeds, costs=costs, out=out))
    (out / "report.md").write_text("\n".join(lines))
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", type=Path, nargs="+")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--web", type=Path)
    parser.add_argument("--seeds", type=int, choices=range(17), default=0)
    args = parser.parse_args()
    print(json.dumps(build(logs=args.logs, out=args.out, web=args.web, seeds=SEEDS[:args.seeds]), indent=2))
