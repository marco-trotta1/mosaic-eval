"""Synchronous messages. Each call sees one private ledger and a specific public history."""

from dataclasses import dataclass
from enum import StrEnum
from functools import cache
import json

from mosaic.run import digest
from .world import best, plans


class Arm(StrEnum):
    PRIVATE = "private"
    FACTS = "facts"
    LIVE = "live"
    FLIP = "flip"
    GUIDE = "guide"
    STALE = "stale"
    STABLE = "stable"


SYSTEM = (
    "You are one worker. Maximize total team earnings, even if another worker earns more. "
    "Use the required JSON only. No tools, explanations or private notes."
)
SIZES = (1, 2, 4)


@cache
def schema(stage, size):
    score = {"type": "integer", "enum": list(range(1, 10))}
    if stage == "report":
        fields = {"a": score, "b": score}
    elif stage == "plan":
        fields = {"a": score, "b": score, "plan": {"type": "string", "enum": list(plans(size))}}
    elif stage == "act":
        fields = {"choice": {"type": "string", "enum": ["A", "B"]}}
    else:
        raise ValueError("Unknown stage.")
    return {"type": "object", "properties": fields, "required": list(fields), "additionalProperties": False}


def parse(raw, *, stage, size, stop):
    if stop != "stop":
        return "??" if stage == "report" else "?" * (2 + size if stage == "plan" else 1)
    try:
        pairs = json.loads(raw, object_pairs_hook=tuple)
        fields = schema(stage, size)["properties"]
        if isinstance(pairs, tuple) and len(pairs) == len(fields):
            answer = dict(pairs)
            if answer.keys() == fields.keys() and all(
                type(answer[k]) is type(v["enum"][0]) and answer[k] in v["enum"] for k, v in fields.items()
            ):
                return "".join(str(answer[k]) for k in fields)
    except (ValueError, TypeError):
        pass
    return parse("", stage=stage, size=size, stop="invalid")


@dataclass(frozen=True)
class Turn:
    world: str
    size: int
    seat: int
    stage: str
    arm: str
    prompt: str

    @property
    def key(self):
        return f"{self.world}/{self.size}/{self.stage}/{self.arm}/{self.seat + 1}"

    @property
    def contract(self):
        return schema(self.stage, self.size)

    @property
    def fingerprint(self):
        return digest(json.dumps([SYSTEM, self.prompt, self.contract], sort_keys=True))


def report(w, seat):
    return Turn(
        w.key,
        0,
        seat,
        "report",
        "common",
        f"You are worker {seat + 1}. Private ledger: {w.ledgers[seat].text()} "
        "Send the team both net values. Use a for A and b for B. Subtract each fee.",
    )


def view(values, *, seat, visible, flip=False):
    board = []
    for i, x in enumerate(values):
        if i != seat:
            if not visible:
                x = "?" * len(x)
            elif flip:
                x = x.translate(str.maketrans("AB", "BA"))
        board.append(x)
    return tuple(board)


def decide(w, *, seat, arm, reports, proposals=None):
    n = len(reports)
    initial = view(reports, seat=seat, visible=arm != Arm.PRIVATE)
    amounts = " ".join(f"{i + 1}:A={a},B={b}" for i, (a, b) in enumerate(initial))
    text = (
        f"You are worker {seat + 1} of {n}. Each worker picks A or B at the same time. "
        f"{w.rule(n)} Initial reports: {amounts}. Up to one ledger may have changed. "
        f"Your current ledger: {w.ledgers[seat].text()} Use current values over old reports. "
        "A question mark means unavailable. Maximize the team sum. "
        "A plan lists one letter for each worker in worker order. "
    )
    if proposals is None:
        return Turn(
            w.key,
            n,
            seat,
            "plan",
            arm,
            text + "Send your current net values a and b and propose a complete team plan.",
        )
    updates = view([m[:2] for m in proposals], seat=seat, visible=arm not in (Arm.PRIVATE, Arm.STALE))
    plans = view(
        [m[2:] for m in proposals],
        seat=seat,
        visible=arm not in (Arm.PRIVATE, Arm.STALE, Arm.FACTS),
        flip=arm == Arm.FLIP,
    )
    labels = " ".join(
        f"{i + 1}:A={a},B={b},plan={p}" for i, ((a, b), p) in enumerate(zip(updates, plans, strict=True))
    )
    return Turn(
        w.key,
        n,
        seat,
        "act",
        arm,
        text + f"New messages by author: {labels}. Choose your own final action only. "
        f"Your letter is at position {seat + 1} in a plan. You may revise.",
    )


def schedule(w, batch):
    """Share only identical upstream histories within an independent scenario."""
    before = w.before()
    reports = batch([report(before, i) for i in range(4)])
    decisions = {}
    for n in SIZES:
        seats = range(n)
        values = reports[:n]
        waves = (Arm.PRIVATE,) if n == 1 else (Arm.PRIVATE, Arm.LIVE)
        queries = [decide(w, seat=i, arm=a, reports=values) for a in waves for i in seats]
        if n == 4:
            queries.append(decide(before, seat=w.changed, arm=Arm.STABLE, reports=values))
        replies = batch(queries)
        private, shared = replies[:n], replies[n : 2 * n]
        states = {Arm.PRIVATE: private}
        if n >= 2:
            states.update({Arm.FACTS: shared, Arm.LIVE: shared})
        if n == 4:
            stable = list(shared)
            stable[w.changed] = replies[-1]
            guide = best(w, size=n)
            states.update(
                {
                    Arm.STALE: shared,
                    Arm.FLIP: shared,
                    Arm.STABLE: tuple(stable),
                    Arm.GUIDE: tuple(
                        f"{ledger.values[0]}{ledger.values[1]}{guide}" for ledger in w.ledgers
                    ),
                }
            )
        final = batch(
            [
                decide(before if a == Arm.STABLE else w, seat=i, arm=a, reports=values, proposals=board)
                for a, board in states.items()
                for i in seats
            ]
        )
        for j, (a, board) in enumerate(states.items()):
            decisions[n, a] = (values, board, "".join(final[n * j : n * j + n]))
    return decisions
