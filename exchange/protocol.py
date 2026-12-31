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


SYSTEM = ("You are one worker. Maximize total team earnings, even if another worker earns more. "
          "Use the required JSON only. No tools, explanations or private notes.")
SIZES = (1, 2, 4)


@cache
def schema(stage, size):
    if stage == "report":
        score = {"type": "integer", "enum": list(range(1, 10))}
        fields = {"a": score, "b": score}
    elif stage == "plan":
        fields = {"plan": {"type": "string", "enum": list(plans(size))}}
    elif stage == "act":
        fields = {"choice": {"type": "string", "enum": ["A", "B"]}}
    else:
        raise ValueError("Unknown stage.")
    return {"type": "object", "properties": fields, "required": list(fields), "additionalProperties": False}


def parse(raw, *, stage, size, stop):
    if stop != "stop":
        return "??" if stage == "report" else "?"*(size if stage == "plan" else 1)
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
        return f"{self.world}/{self.size}/{self.stage}/{self.arm}/{self.seat+1}"

    @property
    def contract(self):
        return schema(self.stage, self.size)

    @property
    def fingerprint(self):
        return digest(json.dumps([SYSTEM, self.prompt, self.contract], sort_keys=True))


def report(w, seat):
    return Turn(w.key, 0, seat, "report", "common",
                f"You are worker {seat+1}. Private ledger: {w.ledgers[seat].text()} "
                "Send the team both net values. Use a for A and b for B. Subtract each fee.")


def view(values, *, seat, visible, flip=False):
    board = []
    for i, x in enumerate(values):
        if i != seat:
            if not visible:
                x = "?"*len(x)
            elif flip:
                x = x.translate(str.maketrans("AB", "BA"))
        board.append(x)
    return tuple(board)


def decide(w, *, seat, arm, reports, proposals=None):
    n = len(reports)
    facts = view(reports, seat=seat, visible=arm != Arm.PRIVATE)
    amounts = " ".join(f"{i+1}:A={a},B={b}" for i,(a,b) in enumerate(facts))
    text = (f"You are worker {seat+1} of {n}. Each worker picks A or B at the same time. "
            f"Private ledger: {w.ledgers[seat].text()} {w.rule(n)} "
            f"Reported net values by worker: {amounts}. A question mark means unavailable. "
            "Maximize total earnings. A plan lists one choice per worker in number order. ")
    if proposals is None:
        return Turn(w.key, n, seat, "plan", arm,
                    text+"Propose a complete team plan. Use your ledger for your own net values.")
    board = view(proposals, seat=seat, visible=arm in (Arm.LIVE, Arm.FLIP, Arm.GUIDE), flip=arm == Arm.FLIP)
    labels = " ".join(f"{i+1}:{p}" for i,p in enumerate(board))
    return Turn(w.key, n, seat, "act", arm,
                text+f"Proposed plans by author: {labels}. Choose ONLY your own final action. You may revise.")


def schedule(w, batch):
    """Share upstream decisions across branches. Never share different histories."""
    reports = batch([report(w, i) for i in range(4)])
    decisions = {}
    for n in SIZES:
        seats = range(n)
        values = reports[:n]
        waves = (Arm.PRIVATE,) if n == 1 else (Arm.PRIVATE, Arm.LIVE)
        proposals = batch([decide(w, seat=i, arm=a, reports=values) for a in waves for i in seats])
        private, shared = proposals[:n], proposals[-n:]
        actions = []
        states = {}
        arms = [Arm.PRIVATE] if n == 1 else [Arm.PRIVATE, Arm.FACTS, Arm.LIVE]
        if n == 4:
            arms += [Arm.FLIP, Arm.GUIDE]
        for a in arms:
            facts, board = values, private if a == Arm.PRIVATE else shared
            if a == Arm.GUIDE:
                facts = tuple(f"{x}{y}" for x,y in (l.values for l in w.ledgers[:n]))
                board = (best(w, size=n),)*n
            states[a] = facts, board
            actions.extend(decide(w, seat=i, arm=a, reports=facts, proposals=board) for i in seats)
        final = batch(actions)
        for j, a in enumerate(arms):
            decisions[n,a] = (*states[a], "".join(final[n*j:n*j+n]))
    return decisions
