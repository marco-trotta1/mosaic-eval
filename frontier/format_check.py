"""Estimate how often the parser changes a score on the same delivered board."""

from statistics import mean

from mosaic.audit import score
from mosaic.tasks import LETTERS, Channel, Task, act_prompt, generate, view
from .protocol import Query, answer


def first_line(row):
    line = (row["raw"].strip().splitlines() or [""])[0].strip()
    if line.startswith("**") and line.endswith("**"):
        line = line[2:-2]
    return answer(dict(row, raw=line), alphabet=LETTERS)


def rescore(trials, *, responses):
    revised = []
    for trial in trials:
        if trial.size != 8:
            continue
        world = generate(task=trial.task, seed=trial.seed)
        choices = []
        for i in range(8):
            board = view(channel=trial.channel, worker=i, sent=trial.sent, guide=trial.guide)
            prompt = act_prompt(world, worker=i, board=board)
            choices.append(first_line(responses[Query(f"seed-{trial.seed}", prompt).key]))
        revised.append(score(world, model=trial.model, channel=trial.channel, sent=trial.sent,
                             actions="".join(choices), tokens=trial.tokens))
    return revised


def compare(trials, *, revised):
    rows = []
    models = list(dict.fromkeys(t.model for t in trials if t.model != "Independent rule"))
    for name in models:
        for task in ("all", *Task):
            group = [t for t in trials if t.size == 8 and t.model == name and task in ("all", t.task)]
            updates = revised.get(name, group)
            row = dict(model=name, task=task)
            for c in Channel:
                original = [t for t in group if t.channel == c]
                changed = [t for t in updates if task in ("all", t.task) and t.channel == c]
                if [(t.seed, t.sent) for t in original] != [(t.seed, t.sent) for t in changed]:
                    raise ValueError("The format check changed a board.")
                row[c + "_invalid"] = sum(t.actions.count("?") for t in original)
                row[c + "_strict"] = mean(100*t.units/8 for t in original)
                row[c + "_first_line"] = mean(100*t.units/8 for t in changed)
            for suffix in ("strict", "first_line"):
                row["effect_" + suffix] = row["live_" + suffix] - row["silent_" + suffix]
            rows.append(row)
    return rows
