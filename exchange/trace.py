"""Write each case as a standalone transcript. Keep malformed and withheld decisions visible."""

from .analysis import NAMES, earned
from .protocol import Arm, parse
from .world import best, payout

FULL = ("llama", "qwen")
PAIRED = ("astra", "fable", *FULL)


def table(head, rows):
    return ["| " + " | ".join(map(str, row)) + " |" for row in (head, ["---"] * len(head), *rows)] + [""]


def raw_name(key):
    return key + ("-pilot.jsonl" if key not in FULL else "-test.jsonl")


def accepted(row, *, enforce=True):
    _, n, stage, _, _ = row["key"].split("/")
    stop = "budget" if enforce and row["reasoning"] > 256 else row["stop"]
    return parse(row["raw"], stage=stage, size=int(n), stop=stop)


def entry(case_rows, key, n, stage, arm, seat):
    return case_rows[key][f"{n}/{stage}/{arm}/{seat + 1}"]


def display(row):
    decoded = accepted(row)
    if "?" in decoded:
        if row["reasoning"] > 256:
            return f"withheld ({row['reasoning']} tokens)"
        return "invalid"
    if len(decoded) == 1:
        return decoded
    return " / ".join(decoded[:2]) + (" · " + decoded[2:] if len(decoded) > 2 else "")


def trace(w, trees, case_rows):
    before = w.before()
    old, goal = best(before, size=4), best(w, size=4)
    lines = [
        f"# {w.task.title()} · case {w.seed}",
        "",
        "[Case index](../cases.md) · [Results](../report.md) · [Rules](../../../docs/exchange-design.md)",
        "",
        w.rule(4),
        "",
        f"Worker {w.changed + 1} receives a private correction after the first reports.",
        f"The initial optimum is **{old}** for {earned(before, old)} points. The revised optimum is **{goal}** for {earned(w, goal)}.",
        f"Keeping the old plan earns {earned(w, old)} points.",
        "",
        *table(
            ["Seat", "Initial net A / B", "Current net A / B", "Required action", "Current ledger"],
            [
                [i + 1, "%d / %d" % b.values, "%d / %d" % c.values, old[i] + " → " + goal[i], c.text()]
                for i, (b, c) in enumerate(zip(before.ledgers, w.ledgers, strict=True))
            ],
        ),
        "## Live conversation",
        "",
        "Round 1 broadcasts the initial A and B values. Round 2 broadcasts the updated values and the proposed plan.",
        "All workers receive the same public messages before they act. Each worker alone sees its current private ledger.",
        "A plan lists the workers in number order. A withheld message appears as question marks to the recipients.",
        "",
    ]
    for key in trees:
        live = trees[key][4, Arm.LIVE][2]
        points = payout(w, live)
        lines.extend(
            [
                f"### {NAMES[key]} · {sum(points)} of {earned(w, goal)}",
                "",
                *table(
                    ["From", "Round 1 · A / B", "Round 2 · A / B and plan", "Final action", "Earned"],
                    [
                        [
                            i + 1,
                            display(entry(case_rows, key, 0, "report", "common", i)),
                            display(entry(case_rows, key, 4, "plan", "live", i)),
                            display(entry(case_rows, key, 4, "act", "live", i)),
                            points[i],
                        ]
                        for i in range(4)
                    ],
                ),
                f"[Original prompts, replies and timing](../{raw_name(key)}) · Filter keys starting with `{w.key}/`.",
                "",
            ]
        )
    lines += [
        "## Replayed branches",
        "",
        "Each cell gives the joint actions and earned points. The stable branch uses the old ledger.",
        "Other branches use the current ledger. The guide replaces the second board. The flip reverses only incoming peer plans.",
        "",
    ]
    rows = []
    for n, a in next(iter(trees.values())):
        active = before if a == Arm.STABLE else w
        ceiling = earned(active, best(active, size=n))
        row = [n, a.value, ceiling]
        for tree in trees.values():
            v = tree[n, a][2]
            row.append(f"{v} · {earned(active, v)}")
        rows.append(row)
    lines += table(["Size", "Board", "Possible", *[NAMES[k] for k in trees]], rows)
    lines += [
        "## All four-worker plans",
        "",
        "Each row gives the earnings for one possible joint choice. The exhaustive search includes partial production.",
        "",
    ]
    from .world import plans

    lines += table(
        ["Joint choice", "Initial earnings", "Revised earnings"],
        [[p, earned(before, p), earned(w, p)] for p in plans(4)],
    )
    return "\n".join(lines)


def write_traces(out, worlds, observations, rows):
    folder = out / "cases"
    folder.mkdir(exist_ok=True)
    index = []
    for w in worlds:
        models = [k for k in PAIRED if w.key in observations[k]]
        trees = {k: observations[k][w.key] for k in models}
        filename = f"{w.key}.md"
        by_seat = {k: {turn.split("/", 1)[1]: row for turn, row in rows[k][w.key].items()} for k in models}
        (folder / filename).write_text(trace(w, trees, by_seat))
        index.append(
            [
                f"[{w.key}](cases/{filename})",
                w.changed + 1,
                earned(w, best(w, size=4)),
                *[earned(w, trees[k][4, Arm.LIVE][2]) if k in trees else "" for k in PAIRED],
            ]
        )
    text = [
        "# All 108 team conversations",
        "",
        "Each row contains one case. Open a case to inspect the two broadcasts, the final decisions and all feasible plans.",
        "Numbers show live earnings. Empty cells indicate that the case falls outside the hosted pilot.",
        "",
        *table(["Case", "Revised seat", "Maximum", *[NAMES[k] for k in PAIRED]], index),
    ]
    (out / "cases.md").write_text("\n".join(text))


def seats(w, tree, key):
    """One row per live seat. The trace keeps original and counterfactual actions separate."""
    before = w.before()
    old = best(before, size=4)
    goal = best(w, size=4)
    reports, plans, final = tree[4, Arm.LIVE]
    points = payout(w, final)
    for i, card in enumerate(w.ledgers):
        yield dict(
            model=NAMES[key],
            case=w.key,
            seat=i + 1,
            changed=i == w.changed,
            initial_a=before.ledgers[i].values[0],
            initial_b=before.ledgers[i].values[1],
            current_a=card.values[0],
            current_b=card.values[1],
            first_report=reports[i],
            new_report=plans[i][:2],
            proposal=plans[i][2:],
            old_best=old[i],
            new_best=goal[i],
            stable_action=tree[4, Arm.STABLE][2][i],
            facts_action=tree[4, Arm.FACTS][2][i],
            live_action=final[i],
            earned=points[i],
        )
