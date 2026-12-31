"""Build the study from the five complete logs. The report makes no model calls."""

import argparse
from dataclasses import asdict
from pathlib import Path

from mosaic.report import fmt, write_csv
from mosaic.tasks import SIZES, Task
from .analysis import LABELS, NAMES, aggregate, budget_gaps, previous, read
from .run import BUDGETS
from .graphics import render


def table(header, rows):
    return ["| " + " | ".join(map(str, row)) + " |"
            for row in [header, ["---", *(["---:"] * (len(header)-1))], *rows]] + [""]


def scores(rows):
    headers = ["Model", "Solo %", "Silent %", "Live %", "Guided %", "Peer effect (pp) · 95% CI",
               "Calls", "p50 ms", "USD"]
    return table(headers, [[f"[{r['model']}]({k}.jsonl)", *(f"{r[m+'_pct']:.1f}"
                           for m in ("solo", "silent", "live", "guided")),
                           f"{r['peer_pp']:+.1f} [{r['low']:.1f}, {r['high']:.1f}]",
                           f"{r['calls']:,}", f"{r['p50_ms']:,.0f}", f"{r['usd']:.2f}"]
                          for k, r in zip(LABELS, rows, strict=True)])


def report(*, stats, summary, pairs, limits, costs, prior, seeds, sensitivity):
    gap = pairs[0]
    n_calls = sum(r["calls"] for r in costs)
    invalid = sum(r["protocol_invalid"] for r in costs)
    over = sum(r["over_256"] for r in costs)
    unresolved = sum(r["low"] <= 0 <= r["high"] for r in sensitivity)
    lines = [
        "# What changes when eight workers share their decisions?", "",
        "[Protocol](../../docs/controlled.md) · [Results](summary.csv) · [All graphics and captions](social/thread.md) · "
        "[Raw data](./) · [Older experiments](../../README.md#hosted-and-local-models--factory)", "",
        "Each team plays Relay, Meet and Book on the same 16 seeds. Each worker gets a private card.",
        "A live board shows all eight messages. A silent board shows only the worker’s own message.",
        "A guided board supplies accurate messages or a complete booking plan.", "",
        "**Peer effect** measures the change in output from the silent board to the live board.",
        "Each seed contributes up to 24 units per board. The three games have equal weight.",
        "A higher effect can reflect a lower silent score. Check both scores before comparing models.", "",
        "![Eight-worker gains with paired intervals](social/01-peer-effect.png)", "",
        "## Eight workers", "", *scores(summary),
        "Solo uses one worker on the live board. All other scores use eight workers and 384 available units per model and board.",
        f"The independent rule earns {fmt(stats['Independent rule', 'all', 8, 'silent_pct'])}% without model calls.",
        "It translates its own code, avoids its own veto and selects the first allowed slot.", "",
        "Costs and request times cover all four team sizes in the primary schedule.",
        "Hosted USD values estimate list prices. Actual subscription charges are unknown.",
        "Local API costs exclude hardware and power. The [cost table](costs.csv) separates controls and additional boards.", "",
        f"Astra minus Fable on the peer effect is **{gap['gap_pp']:+.2f} pp** "
        f"(95% interval {gap['low']:.2f} to {gap['high']:.2f}).",
        f"Astra wins {gap['wins']} seeds, ties {gap['ties']} and loses {gap['losses']}. "
        f"The two-sided Holm-adjusted p-value is {gap['p_holm']:.4g}.",
        "The sample covers public game seeds. It cannot establish a general model ranking.",
        "A wide interval that crosses zero leaves both directions possible.",
        "Google Gemini 4 Carbon remains unscored.", "",
        "## Which tasks explain the effect?", "",
        "Relay requires one correct translation per worker. Meet requires all eight workers to agree on the correct site.",
        "Book gives credit only for eligible slots without collisions. Values show the peer effect in points.", "",
        *table(["Model", "Relay", "Meet", "Book"], [[name, *[fmt(stats[name, t, 8, "peer_pp"], signed=True)
                                                           for t in Task]] for name in NAMES]),
        "Each game offers 128 units per board at size eight. Counts below follow the same order for every game.",
        "Each cell gives silent / live / guided units.", "",
        *table(["Model", "Relay", "Meet", "Book"],
               [[n, *[" / ".join(str(round(1.28*stats[n, t, 8, metric][0]))
                                 for metric in ("silent_pct", "live_pct", "guided_pct")) for t in Task]] for n in NAMES]),
        "### Live output by team size", "",
        "Values give the percentage of available units. The last column gives the change in peer effect per doubling from two to eight workers.", "",
        *table(["Model", "1", "2", "4", "8", "pp per doubling"],
               [[n, *[fmt(stats[n, "all", s, "live_pct"]) for s in SIZES],
                 fmt(stats[n, "all", 8, "pp_per_doubling_2_to_8"], signed=True)] for n in NAMES]),
        "[All estimates by game, board and team size](estimates.csv) · [All primary trials](trials.csv)", "",
        "## How much does the answer contract matter?", "",
        "All five models use one required JSON field with a choice from A through H.",
        "The earlier hosted pilot used free text. The original local study used a constrained JSON string.",
        "Compare live units on the overlapping seeds only. The first-line score reinterprets earlier actions with the original messages fixed.",
        "We changed the prompt, output contract and budget together. The difference cannot isolate a formatting effect.", "",
        *table(["Model", "Seeds", "Possible", "Old strict", "Old first line", "New JSON", "Change vs strict (pp) · 95% CI"],
               [[r["model"], r["n"], r["possible"], r["old_live"], r["old_first_line"], r["new_live"],
                 f"{r['live_change_pp']:+.1f} [{r['low']:.1f}, {r['high']:.1f}]"] for r in prior]),
        "[Matched earlier results](previous.csv) · [Earlier parser check](../frontier/format.csv)", "",
        "## Reasoning and format checks", "",
        f"Across {n_calls:,} calls, {invalid:,} failed the answer contract or stopped early. "
        f"{over:,} exceeded the 256-token threshold.",
        "Both hosted models use low effort. The primary rule accepts at most 256 reported reasoning tokens per request.",
        "A failed message becomes a question mark before the team acts. A failed action earns zero credit.",
        "The rule applies after generation. It does not equalize provider compute.",
        "In Book, removing a choice can prevent a collision. A tighter cutoff can raise the score.",
        "Local zeros mean that the client reports no separate reasoning stream.", "",
        *table(["Primary schedule", "Calls", "Invalid format or stop", "With reasoning", "p95 reasoning tokens", "Over 256", "p95 ms"],
               [[r["model"], r["calls"], r["protocol_invalid"], r["reasoning_nonzero"],
                 f"{r['reasoning_p95']:.0f}", r["over_256"], f"{r['p95_ms']:,.0f}"] for r in costs if r["phase"] == "primary"]),
        "The sensitivity check holds the instruction fixed and changes which replies count.",
        "Each row uses 384 message slots and 384 action slots per board at size eight.",
        "Missing counts include all rejected responses. A changed message can change later decisions.",
        "The runner obtains new responses for changed prompts. It never removes a trial.", "",
        *table(["Model", "Limit", "Missing messages", "Missing live actions", "Live %", "Silent %", "Peer effect (pp) · 95% CI"],
               [[r["model"], r["budget"], r["message_invalid"], r["live_invalid"], f"{r['live_pct']:.1f}",
                 f"{r['silent_pct']:.1f}", f"{r['peer_pp']:+.1f} [{r['low']:.1f}, {r['high']:.1f}]"]
                for r in limits if r["model"] in NAMES[:2]]),
        "The local scores stay fixed across cutoffs. The label “all” removes the cutoff.",
        "[All cutoffs](budgets.csv) · [Trials for all cutoffs](budget-trials.csv)", "",
        "### Does the gap depend on the cutoff?", "",
        "Compare the peer effect for Astra with the effect for Fable. Positive values favor Astra.",
        "Each change uses the same 16 seeds as the primary comparison. The intervals are descriptive.", "",
        *table(["Limit", "Astra minus Fable (pp) · 95% CI", "Change from 256 (pp) · 95% CI"],
               [[r["budget"], f"{r['gap_pp']:+.1f} [{r['low']:.1f}, {r['high']:.1f}]",
                 f"{r['change_pp']:+.1f} [{r['change_low']:.1f}, {r['change_high']:.1f}]"] for r in sensitivity]),
        f"The paired interval for the gap includes zero in {unresolved} of {len(sensitivity)} conditions.",
        "At zero, rejected actions can reduce both live and silent scores. Compare the levels as well as the difference.",
        "[Paired changes at each cutoff](budget-gaps.csv)", "",
        "## Does the result hold across seeds?", "",
        "The first four seeds appeared in the hosted pilot. The next 12 are new to the hosted comparison.",
        "The local models previously ran on all 16 seeds. Each cell gives the live advantage in percentage points.", "",
        *table(["Model", "First 4", "Next 12", "All 16"],
               [[r["model"], f"{r['first4']:+.1f}", f"{r['last12']:+.1f}", f"{r['peer_pp']:+.1f}"] for r in summary]),
        *table(["Seed", *NAMES], [[seed, *[f"{r['effect_pp']:+.1f}" for r in seeds if r["seed"] == seed]]
                                 for seed in dict.fromkeys(r["seed"] for r in seeds)]),
        "[Seed totals and effects](per-seed.csv)", "",
        "## Paired comparisons", "",
        "Subtract the second model’s effect from the first on each seed. W, T and L count wins, ties and losses for the first model.",
        "All intervals use 10,000 paired bootstrap samples of whole seeds. They give pointwise 95% coverage estimates.",
        "The exact test enumerates all 65,536 sign assignments under exchangeability. Holm adjusts the ten two-sided p-values.",
        "Reuse of identical prompts can link seeds. These intervals omit variation across reruns, clients and task generators.", "",
        *table(["First", "Second", "Gap (pp) · 95% CI", "W / T / L", "Exact p", "Holm p"],
               [[r["first"], r["second"], f"{r['gap_pp']:+.1f} [{r['low']:.1f}, {r['high']:.1f}]",
                 f"{r['wins']} / {r['ties']} / {r['losses']}", f"{r['p_exact']:.5g}", f"{r['p_holm']:.5g}"] for r in pairs]),
        "[Full precision](contrasts.csv) · [Run the study](../../docs/controlled.md#reproduce)", "",
    ]
    return "\n".join(lines)


def build(folder, *, out):
    runs = [read(folder / f"{k}.jsonl") for k in LABELS]
    primary, stats, summary, seeds, pairs = aggregate(runs)
    costs = [r for data in runs for r in data.costs]
    limits = [r for data in runs for r in data.limits]
    prior = previous(primary)
    sensitivity = budget_gaps(runs)
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in [("trials", [asdict(t) for t in primary]), ("per-seed", seeds), ("summary", summary),
                       ("budgets", limits), ("budget-gaps", sensitivity), ("contrasts", pairs), ("costs", costs), ("previous", prior)]:
        write_csv(out / f"{name}.csv", rows)
    write_csv(out / "estimates.csv", [dict(model=m, task=t, size=s, metric=k, estimate=v[0], low=v[1], high=v[2])
                                       for (m, t, s, k), v in stats.items()])
    write_csv(out / "budget-trials.csv", [dict(budget="all" if b is None else b, **asdict(t))
                                          for data in runs for b in BUDGETS for t in data.trials[b]])
    (out / "report.md").write_text(report(stats=stats, summary=summary, pairs=pairs, limits=limits,
                                          costs=costs, prior=prior, seeds=seeds, sensitivity=sensitivity))
    render(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    build(args.folder, out=args.out)
