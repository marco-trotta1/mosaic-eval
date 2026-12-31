"""Rebuild the evaluation and all recipient histories without inference."""

import argparse
from collections import defaultdict
from dataclasses import asdict
from decimal import Decimal
from itertools import combinations
import json
from pathlib import Path

import numpy as np

from mosaic.report import write_csv
from .analysis import NAMES, earned, efficiency, estimates, screen, summarize
from .protocol import Arm
from .run import study
from .diagnostics import audit, public_controls
from .dispatch import replay
from .calibration import controls
from .ceiling import bounds as ceiling
from .trace import FULL, PAIRED, accepted, raw_name, table, write_traces, seats
from .world import Task, best, payout, suite


def costs(model, rows):
    times = [r["ms"] for r in rows]
    return dict(
        model=NAMES[model],
        calls=len(rows),
        reconnects=sum(r.get("reconnects", 0) for r in rows),
        timeouts=sum(r.get("timeouts", 0) for r in rows),
        accepted=sum("?" not in accepted(r) for r in rows),
        invalid=sum("?" in accepted(r, enforce=False) for r in rows),
        over=sum(r["reasoning"] > 256 for r in rows),
        input_tokens=sum(r["input"] for r in rows),
        output_tokens=sum(r["output"] for r in rows),
        reasoning=sum(r["reasoning"] for r in rows),
        p50_ms=round(float(np.median(times)), 2),
        p95_ms=round(float(np.percentile(times, 95)), 2),
        usd=round(sum(Decimal(r["usd"]) for r in rows), 6),
        basis="local API" if model in FULL else "list equivalent",
    )


def f(stat, signed=False):
    a, lo, hi = stat
    value = f"{a:+.1f}" if signed else f"{a:.1f}"
    return f"{value} [{lo:.1f}, {hi:.1f}]"


def panel_summary(panel, model, s, c):
    return dict(
        panel=panel,
        model=NAMES[model],
        cases=c["calls"] // 53,
        **{
            k: s[k][0]
            for k in (
                "solo",
                "private",
                "stale",
                "facts",
                "live",
                "flip",
                "guide",
                "stable",
                "public",
                "greedy",
                "old_plan",
                "vs_private",
                "vs_stale",
                "vs_facts",
                "vs_public",
                "late_switch",
            )
        },
        low=s["vs_private"][1],
        high=s["vs_private"][2],
        **{
            k: c[k]
            for k in (
                "calls",
                "p50_ms",
                "p95_ms",
                "usd",
                "basis",
                "over",
                "invalid",
                "reconnects",
                "timeouts",
            )
        },
    )


def score_table(panel, models, stats, usage):
    def row(model):
        s = stats[panel, model]
        c = usage[panel, model]
        return [
            f"[{NAMES[model]}]({raw_name(model)})",
            *[f"{s[x][0]:.1f}" for x in ("solo", "private", "live")],
            f(s["vs_private"], True),
            c["calls"],
            f"{c['p50_ms']:,.0f}",
            f"{c['usd']:.2f}",
        ]

    return table(
        ["Model", "Solo %", "Private %", "Live %", "Gain in pp · 95% interval", "Calls", "p50 ms", "USD"],
        [row(k) for k in models],
    )


def panels(stats, usage, checks):
    sections = []
    for panel, models, title in (
        ("pilot", PAIRED, "Shared pilot · 18 cases"),
        ("full", FULL, "Local screen · 108 cases"),
    ):
        sections += [
            f"## {title}",
            "",
            *score_table(panel, models, stats, usage),
            "A live team sees two broadcasts. Private workers get the same three turns with peer messages hidden.",
            "Prices cover all arms and sizes in this panel. The local pilot rows reuse cases from the full panel.",
            "",
        ]
        if panel == "full":
            sections += [
                "### Did either model clear the screen?",
                "",
                "A model must meet all six requirements in the [frozen plan](../../docs/exchange-design.md#screen-and-falsifiers).",
                "A failure means this run did not demonstrate the specified behavior. It does not establish a general inability.",
                "",
                *table(
                    [
                        "Model",
                        "Solo ≥80",
                        "Live ≥80",
                        "A and B",
                        "Gain >5",
                        "Beats public rule",
                        "Beats stale",
                        "Decision",
                    ],
                    [
                        [r["model"], *["Yes" if v else "No" for v in list(r.values())[1:-1]], r["decision"]]
                        for r in checks
                    ],
                ),
                "The last three checks use lower 95% bounds in percentage points.",
                "",
            ]
        sections += [
            "### What did the second round add?",
            "",
            "Stale withholds new peer messages. Facts reveals current peer values. Live also reveals the proposed plans.",
            "Each worker still sees its own proposal in all three conditions. The last two columns give paired changes in percentage points.",
            "",
            *table(
                ["Model", "Stale %", "Facts %", "Live %", "Live minus stale", "Live minus facts"],
                [
                    [
                        NAMES[k],
                        *[f"{stats[panel, k][m][0]:.1f}" for m in ("stale", "facts", "live")],
                        *[f(stats[panel, k][m], True) for m in ("vs_stale", "vs_facts")],
                    ]
                    for k in models
                ],
            ),
            "### Can the team act on a correction?",
            "",
            "A correct update reports both revised values. An optimal proposal lists every action in the revised optimum.",
            "The switch score checks workers whose ledger stayed fixed but whose optimal action changed.",
            "A worker must choose the old optimum on the stable branch and the new optimum on the live branch.",
            "Average eligible workers within each case first. The stable branch uses a separate final draw.",
            "",
            *table(
                [
                    "Model",
                    "Correct update %",
                    "Sender proposes optimum %",
                    "Peers switch correctly %",
                    "Team optimal %",
                ],
                [
                    [
                        NAMES[k],
                        *[
                            f(stats[panel, k][m])
                            for m in ("correction_true", "leader_plan", "late_switch", "optimum")
                        ],
                    ]
                    for k in models
                ],
            ),
            "### What happens with bad advice?",
            "",
            "Flip reverses A and B in incoming plans only. The sender’s own proposal and all reported values remain intact.",
            "Guide gives all workers accurate current reports and the optimal plan. The public rule sees only task constraints.",
            "Voting executes the most common valid proposal and breaks ties alphabetically.",
            "",
            *table(
                ["Model", "Live %", "Flip %", "Live minus flip (pp)", "Guide %", "Public rule %", "Vote %"],
                [
                    [
                        NAMES[k],
                        *[f"{stats[panel, k][m][0]:.1f}" for m in ("live", "flip")],
                        f(stats[panel, k]["vs_flip"], True),
                        *[f"{stats[panel, k][m][0]:.1f}" for m in ("guide", "public", "vote")],
                    ]
                    for k in models
                ],
            ),
            "### How much work does a team finish?",
            "",
            "The first three columns give mean earnings in points. The last three give percentages of the available optimum.",
            "A larger roster has different constraints. Use the private comparison at the same size to estimate the effect of sharing.",
            "",
            *table(
                ["Model", "1 worker", "2 workers", "4 workers", "1 (%)", "2 (%)", "4 (%)"],
                [
                    [
                        NAMES[k],
                        *[f(stats[panel, k][m + str(n)]) for m in ("output_", "live_") for n in (1, 2, 4)],
                    ]
                    for k in models
                ],
            ),
        ]
    return sections


def audit_choices(model, w, tree, rows):
    result = []
    for (n, arm), (_, _, actions) in tree.items():
        active = w.before() if arm == Arm.STABLE else w
        actual = [rows[f"{w.key}/{n}/act/{arm}/{i + 1}"] for i in range(n)]
        uncapped = "".join(accepted(r, enforce=False) for r in actual)
        if "".join(accepted(r) for r in actual) != actions:
            raise ValueError("The final answers do not match replay.")
        result.append(
            dict(
                model=NAMES[model],
                case=w.key,
                task=w.task,
                size=n,
                arm=arm,
                actions=actions,
                points=earned(active, actions),
                by_worker=" ".join(map(str, payout(active, actions))),
                optimal=best(active, size=n),
                maximum=earned(active, best(active, size=n)),
                efficiency=round(efficiency(active, actions), 6),
                uncapped_actions=uncapped,
                uncapped_final=round(efficiency(active, uncapped), 6),
            )
        )
    return result


def build(folder, *, out):
    out.mkdir(parents=True, exist_ok=True)
    worlds = suite("test")
    world_map = {w.key: w for w in worlds}
    rows, observations, metrics = {}, {}, {}
    conditions = []
    messages = []
    assignments = []
    for key in PAIRED:
        cases, source = study(folder / raw_name(key), name=key, split="test" if key in FULL else "pilot")
        rows[key] = defaultdict(dict)
        for q, r in source.items():
            rows[key][q.split("/")[0]][q] = r
        observations[key] = {w.key: tree for w, tree in cases}
        metrics[key] = {}
        for w, tree in cases:
            if world_map[w.key] != w or len(rows[key][w.key]) != 53:
                raise ValueError("World or turn count differs.")
            results = audit_choices(key, w, tree, source)
            conditions.extend(results)
            messages.extend(seats(w, tree, key))
            live = next(x for x in results if x["size"] == 4 and x["arm"] == Arm.LIVE)
            private = next(x for x in results if x["size"] == 4 and x["arm"] == Arm.PRIVATE)
            choices, secondary = replay(w, tree, fixed_live=live["uncapped_final"])
            assignments.append(dict(model=NAMES[key], case=w.key, **choices))
            primary = summarize(w, tree)
            combined = (primary["stable"] + primary["live"]) / 2
            limit = ceiling(w)
            metrics[key][w.key] = dict(
                model=NAMES[key],
                case=w.key,
                task=w.task,
                **primary,
                **secondary,
                dispatch_vs_public=secondary["dispatch"] - primary["public"],
                stable_live=combined,
                fixed_peers=limit["ceiling"],
                vs_fixed_peers=combined - limit["ceiling"],
                final_impact=(live["uncapped_final"] - private["uncapped_final"])
                - (live["efficiency"] - private["efficiency"]),
                fixed_private=private["uncapped_final"],
                fixed_live=live["uncapped_final"],
                fixed_gain=live["uncapped_final"] - private["uncapped_final"],
            )
    write_traces(out, worlds, observations, rows)
    (out / "worlds.jsonl").write_text("".join(json.dumps(asdict(w), sort_keys=True) + "\n" for w in worlds))
    write_csv(out / "conditions.csv", conditions)
    limits = [dict(case=w.key, **ceiling(w)) for w in worlds]
    write_csv(out / "ceilings.csv", limits)
    exposed = sum(max(r["prior_max"], r["current_max"]) > 100 for r in limits)
    above = sum(r["points"] > r["maximum"] for r in conditions)
    write_csv(out / "messages.csv", messages)
    write_csv(out / "assignments.csv", assignments)
    write_csv(
        out / "cases.csv",
        [
            {k: round(x, 6) if isinstance(x, float) else x for k, x in r.items()}
            for by_model in metrics.values()
            for r in by_model.values()
        ],
    )
    numeric, usage, checks, summary, contrasts, stages = [], {}, [], [], [], []
    all_stats = {}
    modes, bounds, fixed = [], [], []
    for panel, models in (("pilot", PAIRED), ("full", FULL)):
        sample = suite("pilot") if panel == "pilot" else worlds
        for k in models:
            per_seat, fills = audit(panel, k, sample, observations[k], rows[k])
            modes.extend(per_seat)
            bounds.extend(fills)
            selected = [metrics[k][w.key] for w in sample]
            calls = [r for w in sample for r in rows[k][w.key].values()]
            usage[panel, k] = costs(k, calls)
            for stage in ("report", "plan", "act"):
                stages.append(
                    dict(
                        panel=panel,
                        stage=stage,
                        **costs(k, [r for r in calls if r["key"].split("/")[2] == stage]),
                    )
                )
            groups = {"all": selected}
            for task in Task:
                groups[task.value] = [r for r in selected if r["task"] == task]
                groups["without_" + task] = [r for r in selected if r["task"] != task]
            for label, group in groups.items():
                stats = estimates(group)
                numeric.extend(
                    dict(
                        panel=panel,
                        model=NAMES[k],
                        sample=label,
                        n=len(group),
                        metric=m,
                        mean=a,
                        low=low,
                        high=h,
                    )
                    for m, (a, low, h) in stats.items()
                )
                if label == "all":
                    all_stats[panel, k] = stats
            stats = all_stats[panel, k]
            summary.append(panel_summary(panel, k, stats, usage[panel, k]))
            if panel == "full":
                actions = "".join(observations[k][w.key][4, Arm.LIVE][2] for w in sample)
                gates = screen(stats, actions)
                checks.append(
                    dict(
                        model=NAMES[k],
                        **gates,
                        decision="Pass" if all(gates.values()) else "Not demonstrated",
                    )
                )
        fixed.extend(dict(panel=panel, plan=p, score=score) for p, score in public_controls(sample).items())
        for a, b in combinations(models, 2):
            gaps = [
                dict(
                    case=w.key,
                    task=w.task,
                    **{
                        m: metrics[a][w.key][m] - metrics[b][w.key][m]
                        for m in ("live", "vs_private", "vs_stale", "vs_facts", "fixed_gain")
                    },
                )
                for w in sample
            ]
            contrasts.extend(
                dict(panel=panel, first=NAMES[a], second=NAMES[b], metric=m, gap_pp=p, low=lo, high=hi)
                for m, (p, lo, hi) in estimates(gaps).items()
            )
    scripted = controls()
    for file, data in (
        ("calibration", scripted),
        ("summary", summary),
        ("estimates", numeric),
        ("screen", checks),
        ("contrasts", contrasts),
        ("stages", stages),
        ("actions", modes),
        ("bounds", bounds),
        ("fixed", fixed),
    ):
        write_csv(out / (file + ".csv"), data)
    missing = {(r["model"], r["arm"]): r["withheld"] for r in bounds if r["panel"] == "pilot"}
    lines = [
        "# Mosaic Exchange · what happens after a correction?",
        "",
        "[108 conversations](cases.md) · [Frozen protocol](../../docs/exchange-design.md) · [Free-text demonstration](../../docs/exchange-demo.md) · [Score table](summary.csv)",
        "",
        "One private ledger changes after the first report. At least one other worker must change its action to reach the new optimum.",
        "Each team has four workers in the main comparison. A score of 100% matches the best complete plan.",
        "We enumerate all 16 plans, divide each case’s earnings by its optimum and then average cases equally.",
        "The primary gain subtracts private efficiency from live efficiency on the same case.",
        "",
        "The hosted pilot uses the first six cases in each family. The full local study uses 36 per family.",
        "The pilot cannot qualify a model. The sample deliberately selects costly conflicts. It cannot measure their real-world frequency.",
        "Brackets show pointwise 95% intervals from 20,000 stratified bootstrap draws of complete cases.",
        "Timings include startup and concurrency. Hosted USD values estimate list prices. Local costs exclude hardware and power.",
        "",
        f"The Astra client logged {usage['pilot', 'astra']['reconnects']} reconnections during {usage['pilot', 'astra']['calls']} completed turns. "
        "The timings include these events. [Usage by stage](stages.csv)",
        "",
        "## Sensitivity to the reasoning limit",
        "",
        "**Check action coverage before interpreting the primary gain.** A withheld choice earns no points. This can affect live and private decisions differently.",
        "The exploratory analysis accepts all valid final actions on the original histories. It cannot restore earlier messages.",
        "The last column estimates how much this rescoring changes the paired gain.",
        "",
        *table(
            [
                "18-case pilot",
                "Live missing / 72",
                "Private missing / 72",
                "Frozen gain (pp)",
                "All final actions (pp)",
                "Change (pp)",
            ],
            [
                [
                    NAMES[k],
                    missing[NAMES[k], Arm.LIVE],
                    missing[NAMES[k], Arm.PRIVATE],
                    *[
                        f(all_stats["pilot", k][m], True)
                        for m in ("vs_private", "fixed_gain", "final_impact")
                    ],
                ]
                for k in PAIRED
            ],
        ),
        *panels(all_stats, usage, checks),
        "## Could the other three workers ignore the correction?",
        "",
        "Compare the stable and live branches. Give an ideal planner both ledgers, but hold the three unaffected actions fixed across branches.",
        "Allow the revised worker to change its choice. Allow missing decisions, which can prevent collisions.",
        "The planner finds the best mean efficiency across the two branches. This is an upper bound under a specific restriction on behavior.",
        "",
        *table(
            ["Cases", "Model", "Stable and live mean %", "Fixed peers %", "Excess (pp) · 95% interval"],
            [
                [
                    18 if panel == "pilot" else 108,
                    NAMES[k],
                    f"{stats['stable_live'][0]:.1f}",
                    f"{stats['fixed_peers'][0]:.1f}",
                    f(stats["vs_fixed_peers"], True),
                ]
                for (panel, k), stats in all_stats.items()
            ],
        ),
        "A positive lower bound challenges the fixed-peer explanation. Falling below the bound does not establish that workers ignored the update.",
        f"In {exposed} of {len(worlds)} cases a missing truck can beat the best complete assignment on at least one branch.",
        f"Observed scores above 100% occurred in {above} of {len(conditions):,} case, roster and condition records.",
        "This exploratory check leaves the original scores unchanged. [Proof and limitations](../../docs/ceiling.md) · [All maximizing plans](ceilings.csv)",
        "",
        "## How much information did the teams leave unused?",
        "",
        "This exploratory replay replaces the final decisions. It assumes that workers carry out the assigned actions.",
        "The dispatcher sees the public constraints and the two delivered boards. It never sees a private ledger or the answer key.",
        "It chooses the plan with the highest sum under the reported values. The scorer then uses the actual ledgers.",
        "No extra model calls enter this comparison. The dispatcher adds an exact solver. Its output is a system result.",
        "",
        "* **Follow** executes the sole visibly revised proposal. With zero or multiple changes, it uses the proposal vote.",
        "* **Dispatch** uses the latest valid pair for each seat. With no valid report, it assigns both options a value of one.",
        "* **Rotated** moves reported values to the wrong seats. Each case averages the three nonzero cyclic shifts.",
        "* **Public** uses one for both values at every seat. All solver ties use alphabetical order.",
        "",
        *table(
            [
                "Cases",
                "Model",
                "Live %",
                "Follow %",
                "Public %",
                "Rotated %",
                "Dispatch %",
                "Dispatch minus public (pp)",
            ],
            [
                [
                    18 if panel == "pilot" else 108,
                    NAMES[k],
                    *[f"{stats[m][0]:.1f}" for m in ("live", "follow", "public", "rotated", "dispatch")],
                    f(stats["dispatch_vs_public"], True),
                ]
                for (panel, k), stats in all_stats.items()
            ],
        ),
        "The private and public comparisons answer different questions. The public rule already avoids many conflicts.",
        "The rotation check keeps the four reported pairs intact. It tests whether their association with specific workers helps.",
        "",
        *table(
            ["Cases", "Model", "Dispatcher minus live", "Minus all final actions", "Minus rotated"],
            [
                [
                    18 if panel == "pilot" else 108,
                    NAMES[k],
                    *[
                        f(stats[m], True)
                        for m in ("dispatch_vs_live", "dispatch_vs_fixed", "dispatch_vs_rotated")
                    ],
                ]
                for (panel, k), stats in all_stats.items()
            ],
        ),
        "These paired differences use percentage points. The middle contrast admits over-limit final decisions on the original histories.",
        "None of these checks change the screen. [All assignments](assignments.csv) · [Decision rules](../../exchange/dispatch.py)",
        "",
        "## Can the test separate equal solo skill?",
        "",
        "These scripted controls run on the same 108 cases. They receive only the worker prompt and the answer schema.",
        "Each computes the net values correctly. The first ignores peers. The second solves the assignment using the latest visible values.",
        "The third follows the revised worker’s plan when visible. Otherwise it follows its own earlier plan.",
        "These controls test the intervention. They use no model calls. They do not measure real model performance.",
        "",
        *table(
            [
                "Scripted policy",
                "Solo %",
                "Private %",
                "Facts %",
                "Live %",
                "Reversed %",
                "Gain (pp) · 95% interval",
                "Screen",
            ],
            [
                [
                    r["policy"],
                    *[f"{r[m]:.1f}" for m in ("solo", "private", "facts", "live", "flip")],
                    f((r["vs_private"], r["low"], r["high"]), True),
                    "Pass" if r["passes"] else "Fail",
                ]
                for r in scripted
            ],
        ),
        "Both readers reach the same live score. Only the plan follower loses output when the incoming plans reverse.",
        "The result shows why a high team score alone cannot identify how a team coordinates.",
        "[Control implementation](../../exchange/calibration.py) · [Calibration results](calibration.csv)",
        "",
        "## Reasoning and response checks",
        "",
        "Both hosted models use low effort. Reject replies above 256 reported reasoning tokens before the next turn or score.",
        "Local models have no separate reasoning stream and a 64-token generation limit. The study cannot equalize hardware compute.",
        "The sensitivity check admits over-limit final actions only. It holds earlier delivered messages fixed.",
        "The result does not recover a conversation that included a withheld proposal. This check is exploratory.",
        "",
        *table(
            [
                "Pilot model",
                "Over limit",
                "Invalid or stopped",
                "Calls",
                "Live %",
                "With all final actions %",
                "Adjusted gain (pp)",
            ],
            [
                [
                    NAMES[k],
                    usage["pilot", k]["over"],
                    usage["pilot", k]["invalid"],
                    usage["pilot", k]["calls"],
                    *[f(all_stats["pilot", k][m]) for m in ("live", "fixed_live", "fixed_gain")],
                ]
                for k in PAIRED
            ],
        ),
        "### How many actions went missing?",
        "",
        "For each live case, enumerate all binary assignments to missing final choices. Keep the admitted actions fixed.",
        "Average the worst and best assignments separately. These are completion bounds conditional on the recorded messages.",
        "A withheld truck choice can prevent a collision. The primary score can fall outside this range.",
        "The bounds are descriptive. They cannot recover a conversation that never took place.",
        "",
        *table(
            ["Pilot model", "Missing live actions", "Slots", "Minimum %", "Maximum %"],
            [
                [r["model"], r["withheld"], r["slots"], f"{r['min_fill']:.1f}", f"{r['max_fill']:.1f}"]
                for r in bounds
                if r["panel"] == "pilot" and r["arm"] == Arm.LIVE
            ],
        ),
        "[All arms and completion bounds](bounds.csv)",
        "",
        "## Did a worker repeat one action?",
        "",
        "The frozen screen asks whether both letters occur. One team can use both letters while each seat always repeats the same action.",
        "We added this diagnostic after inspecting the first Llama cases. It does not change the screen.",
        "Count complete joint choices separately. A seat varies only if it returns both valid choices across cases.",
        "",
        *table(
            ["Sample", "Model", "Complete", "Distinct", "Most common", "Count", "Seats that vary"],
            [
                [
                    r["panel"],
                    r["model"],
                    r["complete"],
                    r["distinct"],
                    r["most_common"],
                    r["repetitions"],
                    r["active_seats"],
                ]
                for r in modes
                if r["arm"] == Arm.LIVE
            ],
        ),
        "[Actions by position](actions.csv) · [All 16 fixed policies](fixed.csv)",
        "",
        "## Inspect the evidence",
        "",
        "* [Individual trials](conditions.csv) include earned units, exact optima and original decisions before the final cutoff.",
        "* [Message and decision records](messages.csv) link each worker’s proposals to the stable, facts and live actions.",
        "* [Per-case scores](cases.csv) and [case definitions](worlds.jsonl) preserve the experimental unit.",
        "* [All estimates](estimates.csv) include each task and each leave-one-task-out comparison.",
        "* [Paired differences](contrasts.csv) compare only identical samples. [Stage usage](stages.csv) counts actual requests.",
        "* [Screen checks](screen.csv) give all six decisions. [Development runs](development/) stay separate.",
        "* [Run and audit the evaluation](../../docs/exchange.md).",
        "",
    ]
    (out / "report.md").write_text("\n".join(lines))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("--out", required=True, type=Path)
    args = cli.parse_args()
    build(args.folder, out=args.out)
