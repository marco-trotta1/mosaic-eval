"""Three deterministic workers that receive only the public prompt and answer schema."""

from itertools import product
import json
import re

from .analysis import estimates, screen, summarize
from .protocol import Arm, parse, schedule
from .world import suite

BLIND, VALUES, PLANS = "Ignore peers", "Use reported values", "Follow revised plan"


def choose(prompt, values):
    """Enumerate plans using the worker's observed values and public task description."""
    size = len(values)
    docks = re.findall(r"(\d):A=([WXYZ]),B=([WXYZ])", prompt)
    links = re.findall(r"(\d):(same|different)", prompt)
    quota = re.search(r"Batch B holds (\d)", prompt)

    def score(plan):
        pay = [v["AB".index(x)] for v, x in zip(values, plan, strict=True)]
        if docks:
            selected = [(a, b)["AB".index(x)] for (_, a, b), x in zip(docks, plan, strict=True)]
            return sum(v for d, v in zip(selected, pay, strict=True) if selected.count(d) == 1)
        if links:
            return pay[0] + sum(
                pay[i] for i, (_, rule) in enumerate(links, 1) if (plan[i] == plan[i - 1]) == (rule == "same")
            )
        if quota:
            return sum(
                v for v, x in zip(pay, plan, strict=True) if x == "A" or plan.count("B") <= int(quota[1])
            )
        if size != 1:
            raise ValueError("Unknown public production rule.")
        return pay[0]

    return "".join(max(product("AB", repeat=size), key=score))


def message(prompt, contract, *, policy):
    """All three policies compute fees correctly. Only the final decision rule differs between the two readers."""
    i = int(re.search(r"You are worker (\d)", prompt)[1]) - 1
    gross_a, fee_a, gross_b, fee_b = map(
        int, re.search(r"A pays (\d+) minus (\d+). B pays (\d+) minus (\d+)", prompt).groups()
    )
    a, b = gross_a - fee_a, gross_b - fee_b
    if "Initial reports:" not in prompt:
        return dict(a=a, b=b)
    n = int(re.search(r"worker \d of (\d)", prompt)[1])
    plan = ("A" if a > b else "B") * n
    if policy == PLANS and "choice" in contract["properties"]:
        first, last = prompt.split("New messages by author: ")
        prior = {j: (x, y) for j, x, y in re.findall(r"(\d):A=(\d),B=(\d)", first)}
        for j, x, y, proposal in re.findall(r"(\d):A=(\d),B=(\d),plan=([AB]+)", last):
            if prior[j] != (x, y) or int(j) == i + 1:
                plan = proposal
            if prior[j] != (x, y):
                break
        return dict(choice=plan[i])
    if policy != BLIND:
        observed = {int(j) - 1: (int(x), int(y)) for j, x, y in re.findall(r"(\d):A=(\d),B=(\d)", prompt)}
        observed[i] = (a, b)
        if len(observed) == n:
            plan = choose(prompt, [observed[j] for j in range(n)])
    if "plan" in contract["properties"]:
        return dict(a=a, b=b, plan=plan)
    return dict(choice=plan[i])


def controls():
    results = []
    for policy in (BLIND, VALUES, PLANS):

        def batch(turns):
            return tuple(
                parse(
                    json.dumps(message(t.prompt, t.contract, policy=policy)),
                    stage=t.stage,
                    size=t.size,
                    stop="stop",
                )
                for t in turns
            )

        actions = []
        rows = []
        for w in suite("test"):
            tree = schedule(w, batch)
            rows.append(dict(case=w.key, task=w.task, **summarize(w, tree)))
            actions.extend(tree[4, Arm.LIVE][2])
        stats = estimates(rows)
        results.append(
            dict(
                policy=policy,
                cases=len(rows),
                **{
                    key: stats[key][0]
                    for key in (
                        "solo",
                        "private",
                        "facts",
                        "live",
                        "stale",
                        "flip",
                        "vs_private",
                        "vs_stale",
                        "vs_facts",
                        "vs_flip",
                    )
                },
                low=stats["vs_private"][1],
                high=stats["vs_private"][2],
                passes=all(screen(stats, actions).values()),
            )
        )
    return results
