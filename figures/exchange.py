"""The shared pilot and the full screen always use separate panels."""

from .chart import Plot, matrix, read
from exchange.analysis import NAMES
from exchange.world import Task, generate, payout, best

ORDER = ("astra", "fable", "llama", "qwen")
LOCAL = ("llama", "qwen")
PILOT = "18 paired cases  ·  Four workers  ·  Hosted replies over 256 reported reasoning tokens are withheld"
COMPLETE = "108 paired cases  ·  Four workers  ·  36 cases per task  ·  Local models only"


def build(src, out):
    data = read(src / "estimates.csv")
    points = {
        (r["panel"], r["model"], r["sample"], r["metric"]): tuple(
            float(r[k]) for k in ("mean", "low", "high")
        )
        for r in data
    }
    costs = {(r["panel"], r["model"]): r for r in read(src / "summary.csv")}

    def stat(k, m, *, panel="pilot", sample="all"):
        return points[panel, NAMES[k], sample, m]

    def row(label, metric, signed=False):
        values = [stat(k, metric)[0] for k in ORDER]
        return (
            label,
            "pp" if signed else "%",
            [f"{v:+.1f}" if signed else f"{v:.1f}%" for v in values],
            values,
        )

    def cost(label, unit, key, fmt):
        return label, unit, [format(float(costs["pilot", NAMES[k]][key]), fmt) for k in ORDER], None

    matrix(
        out / "06-exchange.png",
        title="Mosaic Exchange  ·  18 matched pilot cases",
        models=["GPT-6.3|Astra", "Claude|Fable 5.2", "Llama 3.2|3B", "Qwen3.5|4B"],
        sections=[
            (
                "Efficiency",
                [
                    row("One worker", "solo"),
                    row("Private decisions", "private"),
                    row("Initial reports only", "stale"),
                    row("Peer values only", "facts"),
                    row("Full conversation", "live"),
                    row("Supplied plan", "guide"),
                ],
            ),
            (
                "Gain",
                [
                    row("Over private", "vs_private", True),
                    row("Over initial reports", "vs_stale", True),
                    row("Over peer values", "vs_facts", True),
                ],
            ),
            (
                "Recovery",
                [
                    row("Correct update", "correction_true"),
                    row("Peers switch correctly", "late_switch"),
                    row("Optimal team plan", "optimum"),
                ],
            ),
            (
                "Budget",
                [
                    cost(">256 reasoning tokens", "of 954", "over", ",.0f"),
                    row("All final actions", "fixed_live"),
                    cost("Median latency", "ms", "p50_ms", ",.0f"),
                    cost("Listed cost", "USD", "usd", ",.2f"),
                ],
            ),
        ],
        note="Four workers unless stated. The cutoff excludes 32 of 72 live Claude actions. Rescoring keeps messages fixed.",
    )

    def grouped(filename, title, labels, metric, *, panel="pilot", xlabel="", note=PILOT):
        models = ORDER if panel == "pilot" else LOCAL
        n = len(labels)
        lower, upper = (-5, 105)
        ticks = range(0, 101, 20)
        if panel == "full":
            lower, upper = -60, 15
            ticks = range(-60, 11, 10)
        p = Plot(
            title,
            names=models,
            legend=NAMES,
            metric=metric,
            labels=[((i + 0.5) / n, label) for i, (label, _) in enumerate(labels)],
            ticks=ticks,
            bounds=(lower, upper),
            note=note,
            xlabel=xlabel,
        )
        for i, (_, m) in enumerate(labels):
            for j, k in enumerate(models):
                x = (i + 0.5 + (j - (len(models) - 1) / 2) * 0.69 / len(models)) / n
                p.dot(k, x, stat(k, m, panel=panel), r=14)
        p.save(out / filename)

    grouped(
        "07-boards.png",
        "Mosaic Exchange  ·  What changes with the messages?",
        [
            ("Private", "private"),
            ("Initial only", "stale"),
            ("Peer values", "facts"),
            ("Full", "live"),
            ("Reversed plans", "flip"),
            ("Guided", "guide"),
        ],
        "Share of optimal earnings (%)",
        xlabel="Information available before the final action",
    )
    grouped(
        "08-recovery.png",
        "Mosaic Exchange  ·  Who acts on the correction?",
        [
            ("Initial reports", "initial_truth"),
            ("Revised values", "correction_true"),
            ("Sender’s plan", "leader_plan"),
            ("Peers switch", "late_switch"),
            ("Joint outcome", "optimum"),
        ],
        "Mean correct share (%)",
        xlabel="Correct reports, proposals and decisions after a private change",
    )
    grouped(
        "09-budget.png",
        "Mosaic Exchange  ·  What did the cutoff change?",
        [
            ("Private", "private"),
            ("Private, rescored", "fixed_private"),
            ("Live", "live"),
            ("Live, rescored", "fixed_live"),
        ],
        "Share of optimal earnings (%)",
        xlabel="Rescoring admits over-limit final actions. It keeps the original message history.",
    )

    def paired(label, metric, signed=False, task="all"):
        cells = []
        for key in LOCAL:
            v, low, high = stat(key, metric, panel="full", sample=task)
            cells.extend([f"{v:+.1f}" if signed else f"{v:.1f}%", f"[{low:.1f}, {high:.1f}]"])
        return label, "pp" if signed else "%", cells, None

    matrix(
        out / "10-local.png",
        title="Mosaic Exchange  ·  108 local cases",
        models=["Llama 3.2|3B", "95%|interval", "Qwen3.5|4B", "95%|interval"],
        sections=[
            (
                "Efficiency",
                [
                    paired("One worker", "solo"),
                    paired("Private decisions", "private"),
                    paired("Full conversation", "live"),
                    paired("Public rule", "public"),
                    paired("Supplied plan", "guide"),
                ],
            ),
            (
                "Peer gain",
                [
                    paired("All tasks", "vs_private", True),
                    *[paired(g.title(), "vs_private", True, g) for g in ("freight", "grid", "batch")],
                ],
            ),
            (
                "Messages",
                [
                    paired("Over initial reports", "vs_stale", True),
                    paired("Over peer values", "vs_facts", True),
                    paired("Over reversed plans", "vs_flip", True),
                ],
            ),
            (
                "Recovery",
                [
                    paired("Correct update", "correction_true"),
                    paired("Peers switch correctly", "late_switch"),
                    paired("Optimal team plan", "optimum"),
                ],
            ),
        ],
        note="Four workers unless stated. Each interval resamples whole cases within each task. Blue marks the reference.",
    )
    grouped(
        "11-local-effects.png",
        "Mosaic Exchange  ·  What does a second round add?",
        [
            ("Private", "vs_private"),
            ("Initial reports", "vs_stale"),
            ("Updated facts", "vs_facts"),
            ("Reversed plans", "vs_flip"),
            ("Public rule", "vs_public"),
        ],
        "Live advantage (percentage points)",
        panel="full",
        xlabel="Comparison condition",
        note=COMPLETE,
    )
    p = Plot(
        "Mosaic Exchange  ·  Team size and production",
        names=ORDER,
        legend=NAMES,
        metric="Mean earnings per team (points)",
        labels=[((i + 0.5) / 3, str(n)) for i, n in enumerate((1, 2, 4))],
        ticks=range(0, 36, 5),
        bounds=(0, 35),
        note="18 cases  ·  Three calls per worker  ·  Roster rules vary  ·  Hosted cutoff of 256 reported reasoning tokens",
        xlabel="Workers per team",
    )
    for i, n in enumerate((1, 2, 4)):
        for j, k in enumerate(ORDER):
            p.dot(k, (i + 0.5 + (j - 1.5) * 0.16) / 3, stat(k, f"output_{n}"), r=15)
    p.save(out / "12-production.png")

    scripted = read(src / "calibration.csv")

    def reference(label, metric):
        cells = [f"{float(r[metric]):.1f}%" for r in scripted]
        return label, "%", cells, None

    matrix(
        out / "13-calibration.png",
        title="Mosaic Exchange  ·  Same solo score, different teams",
        models=["Ignore|peers", "Use reported|values", "Follow the|revised plan"],
        sections=[
            (
                "Starting point",
                [reference("One worker", "solo"), reference("Private decisions", "private")],
            ),
            (
                "Team output",
                [
                    reference("Initial reports only", "stale"),
                    reference("Peer values only", "facts"),
                    reference("Full conversation", "live"),
                    reference("Reversed plans", "flip"),
                ],
            ),
            (
                "Peer gain",
                [
                    (
                        "Live minus private",
                        "pp",
                        [f"{float(r['vs_private']):+.1f}" for r in scripted],
                        None,
                    ),
                    (
                        "95% interval",
                        "pp",
                        [f"[{float(r['low']):.1f}, {float(r['high']):.1f}]" for r in scripted],
                        None,
                    ),
                ],
            ),
            (
                "Screen",
                [
                    (
                        "All six checks",
                        "",
                        ["Pass" if r["passes"] == "True" else "Fail" for r in scripted],
                        None,
                    )
                ],
            ),
        ],
        note="Scripted controls only  ·  108 cases  ·  No language model calls  ·  All policies see the same worker interface",
    )
    example = [
        r for r in read(src / "messages.csv") if r["case"] == "freight-62002" and r["model"] == NAMES["astra"]
    ]
    actual = "".join(r["live_action"] for r in example)
    informed = "".join(r["facts_action"] for r in example)
    if (actual, informed, [r["proposal"] for r in example]) != (
        "ABAB",
        "BBAB",
        ["BBAB", "ABAA", "ABAA", "ABAA"],
    ):
        raise ValueError("The cited Freight case differs from the recorded study.")

    incident = generate(Task.FREIGHT, seed=62002, revision=True)

    def assignment(plan):
        docks = [pair["AB".index(x)] for pair, x in zip(incident.docks, plan, strict=True)]
        earnings = payout(incident, plan)
        maximum = sum(payout(incident, best(incident, size=4)))
        return [
            ("Dock", "", docks, None),
            ("Earnings", f"{sum(earnings)} of {maximum}", list(map(str, earnings)), None),
        ]

    def trace_row(label, field):
        return label, "", [r[field] for r in example], None

    def reported(label, field):
        return label, "A / B", [" / ".join(r[field]) for r in example], None

    matrix(
        out / "14-handoff.png",
        title="GPT-6.3 Astra  ·  A correct proposal, then a collision",
        models=["Worker 1", "Worker 2", "Worker 3", "Worker 4"],
        sections=[
            (
                "Reports",
                [
                    reported("Initial values", "first_report"),
                    reported("Updated values", "new_report"),
                    trace_row("Proposed plan", "proposal"),
                ],
            ),
            (
                "No peer plans",
                [
                    trace_row("Action", "facts_action"),
                    *assignment(informed),
                ],
            ),
            (
                "Peer plans",
                [
                    trace_row("Action", "live_action"),
                    *assignment(actual),
                ],
            ),
        ],
        note="Freight 62002  ·  Only worker 1’s ledger changed. Workers 1 and 4 both took dock W and earned zero.",
    )

    matrix(
        out / "15-dispatch.png",
        title="Mosaic Exchange  ·  Same messages, different decisions",
        models=["Llama 3.2|3B", "95%|interval", "Qwen3.5|4B", "95%|interval"],
        sections=[
            (
                "Team",
                [
                    paired("Workers decide", "live"),
                    paired("Vote on proposals", "vote"),
                    paired("Follow the update", "follow"),
                ],
            ),
            (
                "Solver",
                [
                    paired("Public rules only", "public"),
                    paired("Rotated values", "rotated"),
                    paired("Reported values", "dispatch"),
                ],
            ),
            (
                "Solver gain",
                [
                    paired("Over worker decisions", "dispatch_vs_live", True),
                    paired("Over public rules", "dispatch_vs_public", True),
                    paired("Over rotated values", "dispatch_vs_rotated", True),
                ],
            ),
        ],
        note="108 cases  ·  Offline replay replaces the final choices with assignments. The solver sees no private ledgers.",
    )

    p = Plot(
        "Mosaic Exchange  ·  What changes when workers can talk?",
        names=ORDER,
        metric="Live minus private efficiency (percentage points)",
        labels=[((x - 46) / 30, f"{x}%") for x in range(50, 76, 5)],
        ticks=range(-30, 41, 10),
        bounds=(-32, 42),
        xlabel="Private efficiency with four workers",
        note="18 cases  ·  Hosted cutoff of 256 reported reasoning tokens  ·  Rescoring admits all final actions on fixed histories",
    )
    for k in ORDER:
        x = (stat(k, "private")[0] - 46) / 30
        label = "Fable 5.2 · cutoff" if k == "fable" else NAMES[k]
        p.dot(k, x, stat(k, "vs_private"), label, left=k == "llama", shift=33 if k == "fable" else 0)
    x = (stat("fable", "fixed_private")[0] - 46) / 30
    p.dot("fable", x, stat("fable", "fixed_gain"), "Fable 5.2 · rescored")
    p.save(out / "16-pilot.png")
