"""Use independent scenarios as clusters. No learned judge is involved."""

from collections import Counter
from functools import cache
from statistics import mean

import numpy as np

from .protocol import Arm
from .world import best, greedy, payout

NAMES = {
    "llama": "Llama 3.2 3B",
    "qwen": "Qwen3.5 4B",
    "astra": "GPT-6.3 Astra",
    "fable": "Claude Fable 5.2",
}
DRAWS = 20000
SEED = 74019


def earned(w, p):
    return sum(payout(w, p))


def efficiency(w, p):
    return 100 * earned(w, p) / earned(w, best(w, size=len(p)))


def vote(messages):
    plans = [m[2:] for m in messages if "?" not in m]
    counts = Counter(plans)
    return min(counts, key=lambda p: (-counts[p], p)) if counts else "?" * 4


def summarize(w, tree):
    before = w.before()
    target = best(w, size=4)
    old = best(before, size=4)
    initial, proposals, actions = tree[4, Arm.LIVE]
    current = [p[:2] for p in proposals]
    plans = [p[2:] for p in proposals]
    stable = tree[4, Arm.STABLE][2]
    needs = [i for i in range(4) if i != w.changed and target[i] != old[i]]
    assert needs
    truth = ["%d%d" % c.values for c in w.ledgers]
    prior_truth = ["%d%d" % c.values for c in before.ledgers]
    data = {a.value: efficiency(before if a == Arm.STABLE else w, tree[4, a][2]) for a in Arm}
    for n in (1, 2, 4):
        live = tree[n, Arm.PRIVATE if n == 1 else Arm.LIVE][2]
        data[f"output_{n}"] = earned(w, live)
        data[f"capacity_{n}"] = earned(w, best(w, size=n))
        data[f"live_{n}"] = efficiency(w, live)
        data[f"private_{n}"] = efficiency(w, tree[n, Arm.PRIVATE][2])
    for metric, plan in (
        ("always_a", "AAAA"),
        ("greedy", greedy(w, size=4)),
        ("public", best(w, size=4, public=True)),
        ("old_plan", old),
        ("vote", vote(proposals)),
        ("self", "".join(p[i] for i, p in enumerate(plans))),
    ):
        data[metric] = efficiency(w, plan)
    for other in ("private", "stale", "facts", "flip", "public", "vote", "stable", "greedy", "old_plan"):
        data["vs_" + other] = data["live"] - data[other]
    data.update(
        solo=data["live_1"],
        optimum=100 * (actions == target),
        initial_truth=25 * sum(x == y for x, y in zip(initial, prior_truth, strict=True)),
        proposal_truth=25 * sum(x == y for x, y in zip(current, truth, strict=True)),
        correction_true=100 * (current[w.changed] == truth[w.changed]),
        leader_plan=100 * (plans[w.changed] == target),
        plans_optimal=25 * plans.count(target),
        adopted=25 * sum(actions[i] == plans[i][i] and actions[i] != "?" for i in range(4)),
        consensus=100 * (len(set(plans)) == 1 and "?" not in plans[0]),
        late_switch=100 * mean(actions[i] == target[i] and stable[i] == old[i] for i in needs),
        peer_correct=100 * mean(actions[i] == target[i] for i in needs),
        flip_switch=25
        * sum({x, y} == {"A", "B"} for x, y in zip(actions, tree[4, Arm.FLIP][2], strict=True)),
        b_share=25 * actions.count("B"),
        invalid=25 * actions.count("?"),
        slope=(data["output_4"] - data["output_1"]) / 2,
    )
    return data


@cache
def resamples(per_task, tasks):
    rng = np.random.default_rng(SEED)
    blocks = [
        rng.integers(0, per_task, size=(DRAWS, per_task), dtype=np.int32) + i * per_task
        for i in range(tasks)
    ]
    samples = np.concatenate(blocks, axis=1)
    return samples


def estimates(rows):
    groups = sorted({r["task"] for r in rows})
    samples = sorted(rows, key=lambda r: (r["task"], r["case"]))
    if (
        len({r["case"] for r in rows}) != len(rows)
        or len(set(Counter(r["task"] for r in rows).values())) != 1
    ):
        raise ValueError("The sample must contain distinct, balanced cases.")
    counts = resamples(len(rows) // len(groups), len(groups))
    metrics = [k for k in samples[0] if k not in ("case", "task", "model")]
    values = np.array([[r[k] for k in metrics] for r in samples], dtype=float)
    # Bootstrap multiplicities give one weight per independent case across all columns.
    weights = np.zeros((DRAWS, len(rows)), dtype=np.int16)
    np.add.at(weights, (np.arange(DRAWS)[:, None], counts), 1)
    draws = weights @ values / len(rows)
    q = np.percentile(draws, [2.5, 97.5], axis=0)
    return {
        m: tuple(round(float(v), 6) for v in (values[:, i].mean(), q[0, i], q[1, i]))
        for i, m in enumerate(metrics)
    }


def screen(stats, actions):
    return {
        "solo_at_least_80": stats["solo"][0] >= 80,
        "live_at_least_80": stats["live"][0] >= 80,
        "both_actions": set("AB") <= set(actions),
        "private_gain_lower_above_5": stats["vs_private"][1] > 5,
        "public_gain_lower_above_0": stats["vs_public"][1] > 0,
        "second_round_lower_above_0": stats["vs_stale"][1] > 0,
    }
