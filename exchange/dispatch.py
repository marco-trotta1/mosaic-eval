"""Replay public broadcasts with alternative rules for making a joint decision."""

from statistics import mean

from .analysis import efficiency, vote
from .calibration import choose
from .protocol import Arm


def assign(rule, *, initial, proposals):
    """Do not pass a world, ledger, private correction, final decision or answer key."""
    changed = []
    values = []
    for i, (old, message) in enumerate(zip(initial, proposals, strict=True)):
        new = message[:2]
        if "?" not in old + new and old != new:
            changed.append(i)
        latest = old if "?" in new else new
        values.append((1, 1) if "?" in latest else tuple(map(int, latest)))
    index = changed[0] if len(changed) == 1 else None
    return dict(
        identified=0 if index is None else index + 1,
        follow=vote(proposals) if index is None else proposals[index][2:],
        dispatch=choose(rule, values),
        rotated=[choose(rule, values[j:] + values[:j]) for j in range(1, 4)],
    )


def replay(w, tree, *, fixed_live):
    initial, proposals, actual = tree[4, Arm.LIVE]
    result = assign(w.rule(4), initial=initial, proposals=proposals)
    organized = efficiency(w, result["dispatch"])
    placebo = mean(efficiency(w, p) for p in result["rotated"])
    live = efficiency(w, actual)
    metrics = dict(
        identified=100 * (result["identified"] == w.changed + 1),
        follow=efficiency(w, result["follow"]),
        dispatch=organized,
        rotated=placebo,
        dispatch_vs_live=organized - live,
        dispatch_vs_fixed=organized - fixed_live,
        dispatch_vs_rotated=organized - placebo,
    )
    result["rotated_plans"] = " ".join(result.pop("rotated"))
    return dict(**result, live=actual), metrics
