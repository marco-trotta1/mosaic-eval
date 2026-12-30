"""Regenerate every prompt and derive scores from raw replies without a model."""

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

from .run import FORMAT, OPTIONS, source_id
from .tasks import (
    LETTERS, SIZES, Channel, Task, World, act_prompt, credit, generate, guidance,
    ideal_actions, send_prompt, view,
)


@dataclass(frozen=True)
class Trial:
    model: str
    seed: int
    task: Task
    size: int
    channel: Channel
    sent: str
    guide: str
    actions: str
    earned: str
    units: int
    individual: int
    tokens: int


def score(world: World, *, model: str, channel: Channel, sent: str, actions: str, tokens: int) -> Trial:
    points = credit(world, actions=actions)
    size = len(actions)
    guide = guidance(world, size=size)
    goal = ideal_actions(world, board=guide)
    individual = sum(points)
    if world.task == Task.MEET:
        individual = sum(a == b for a, b in zip(actions, goal, strict=True))
    return Trial(model, world.seed, world.task, size, channel, sent, guide, actions,
                 "".join(map(str, points)), sum(points), individual, tokens)


def independent(world: World, *, size: int) -> Trial:
    # Each worker uses only its own card and ignores peers.
    guide = guidance(world, size=size)
    if world.task == Task.BOOK:
        sent = "".join(row[0] for row in world.cards[:size])
        actions = sent
    elif world.task == Task.MEET:
        sent = guide
        actions = "".join(next(x for x in world.order if x != veto) for veto in sent)
    else:
        sent = guide
        actions = "".join(world.keys[i][LETTERS.index(x)] for i, x in enumerate(sent))
    return score(world, model="Independent rule", channel=Channel.SILENT,
                 sent=sent, actions=actions, tokens=0)


def replay(path: Path) -> tuple[dict, list[dict], list[Trial]]:
    with path.open() as src:
        meta = json.loads(next(src))
        rows = [json.loads(line) for line in src]
    if meta["source"] != source_id() or meta["options"] != OPTIONS or meta["format"] != FORMAT:
        raise ValueError(f"{path} uses a different protocol or source revision.")
    if not meta["seeds"] or len(set(meta["seeds"])) != len(meta["seeds"]):
        raise ValueError("The seed list must be nonempty and unique.")
    cache = {}
    for row in rows:
        try:
            choice = json.loads(row["raw"])
        except json.JSONDecodeError:
            choice = None
        expected = choice if choice in FORMAT["enum"] else "?"
        if expected != row["answer"] or row["prompt"] in cache:
            raise ValueError("The log contains an inconsistent answer or a duplicate prompt.")
        if not (0 < row["input_tokens"] <= OPTIONS["num_ctx"]
                and 0 < row["output_tokens"] <= OPTIONS["num_predict"]
                and row["ms"] > 0 and row["server_ns"] > 0):
            raise ValueError("A request has invalid token counts or timing.")
        cache[row["prompt"]] = row

    used = set()

    def read(prompt: str) -> dict:
        if prompt not in cache:
            raise ValueError(f"{path} lacks the prompt {prompt!r}.")
        used.add(prompt)
        return cache[prompt]

    trials = []
    for seed in meta["seeds"]:
        for task in Task:
            world = generate(task=task, seed=seed)
            messages = [read(send_prompt(world, worker=i)) for i in range(max(SIZES))]
            for size in SIZES:
                sent = "".join(row["answer"] for row in messages[:size])
                guide = guidance(world, size=size)
                for channel in Channel:
                    replies = []
                    for i in range(size):
                        board = view(channel=channel, worker=i, sent=sent, guide=guide)
                        replies.append(read(act_prompt(world, worker=i, board=board)))
                    actions = "".join(r["answer"] for r in replies)
                    tokens = sum(r["input_tokens"] + r["output_tokens"] for r in messages[:size] + replies)
                    trials.append(score(world, model=meta["model"], channel=channel,
                                        sent=sent, actions=actions, tokens=tokens))
    if len(used) != len(rows):
        raise ValueError(f"{path} contains unexpected prompts.")
    return meta, rows, trials


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", nargs="+", type=Path)
    for log in parser.parse_args().logs:
        metadata, calls, results = replay(log)
        print(metadata["model"], len(calls), "unique requests,", len(results), "scored teams")
