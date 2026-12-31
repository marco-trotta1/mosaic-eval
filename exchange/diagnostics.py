"""Exploratory checks for fixed seat behavior and missing final actions."""

from collections import Counter
from itertools import product
from statistics import mean

from .analysis import NAMES, efficiency
from .protocol import Arm
from .trace import accepted
from .world import plans


def envelope(world, actions):
    replacements = (x if x in "AB" else "AB" for x in actions)
    possible = [efficiency(world, "".join(xs)) for xs in product(*replacements)]
    return min(possible), max(possible)


def fixed_policy(actions):
    valid = [p for p in actions if "?" not in p]
    freq = Counter(valid)
    modal = min(freq, key=lambda p: (-freq[p], p)) if valid else ""
    varies = [set(p[i] for p in actions if p[i] != "?") == {"A", "B"} for i in range(4)]
    return dict(
        complete=len(valid),
        distinct=len(freq),
        most_common=modal,
        repetitions=freq[modal],
        active_seats=sum(varies),
        seen_both=" ".join(str(i + 1) for i, v in enumerate(varies) if v),
    )


def audit(panel, k, worlds, trees, logs):
    common = dict(panel=panel, model=NAMES[k], cases=len(worlds))
    modes = []
    bounds = []
    for arm in Arm:
        actions = [trees[w.key][4, arm][2] for w in worlds]
        modes.append(dict(**common, arm=arm, **fixed_policy(actions)))
        admitted, actual, minima, maxima = [], [], [], []
        for w, choices in zip(worlds, actions, strict=True):
            seat_rows = [logs[w.key][f"{w.key}/4/act/{arm}/{i}"] for i in range(1, 5)]
            raw = "".join(accepted(r, enforce=False) for r in seat_rows)
            target = w.before() if arm == Arm.STABLE else w
            admitted.append(efficiency(target, choices))
            actual.append(efficiency(target, raw))
            low, high = envelope(target, choices)
            minima.append(low)
            maxima.append(high)
        bounds.append(
            dict(
                **common,
                arm=arm,
                slots=len(actions) * 4,
                withheld=sum(p.count("?") for p in actions),
                primary=round(mean(admitted), 6),
                all_final=round(mean(actual), 6),
                min_fill=round(mean(minima), 6),
                max_fill=round(mean(maxima), 6),
            )
        )
    return modes, bounds


def public_controls(worlds):
    rows = []
    for w in worlds:
        rows.append({p: efficiency(w, p) for p in plans(4)})
    return {p: round(mean(row[p] for row in rows), 6) for p in plans(4)}
