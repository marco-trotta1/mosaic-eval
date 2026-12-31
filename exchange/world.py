"""Three production problems with exact, small action spaces."""

from dataclasses import dataclass, replace
from enum import StrEnum
from itertools import product
from random import Random


class Task(StrEnum):
    FREIGHT = "freight"
    GRID = "grid"
    BATCH = "batch"


@dataclass(frozen=True)
class Ledger:
    gross_a: int
    fee_a: int
    gross_b: int
    fee_b: int

    @property
    def values(self):
        return self.gross_a - self.fee_a, self.gross_b - self.fee_b

    def text(self):
        return f"A pays {self.gross_a} minus {self.fee_a}. B pays {self.gross_b} minus {self.fee_b}."


@dataclass(frozen=True)
class World:
    task: Task
    seed: int
    ledgers: tuple[Ledger, ...]
    docks: tuple[str, ...]
    links: str
    quota: int
    changed: int = -1
    original: Ledger | None = None

    def before(self):
        if self.original is None:
            return self
        cards = list(self.ledgers)
        cards[self.changed] = self.original
        return replace(self, ledgers=tuple(cards), original=None, changed=-1)

    @property
    def key(self):
        return f"{self.task}-{self.seed}"

    def rule(self, size):
        if size == 1:
            return "You work alone. Either option earns its net value."
        match self.task:
            case Task.FREIGHT:
                mapping = " ".join(f"{i + 1}:A={a},B={b}" for i, (a, b) in enumerate(self.docks[:size]))
                return (
                    f"Dock assignments by worker are {mapping}. "
                    "If two or more trucks use the same dock, all trucks at that dock earn zero."
                )
            case Task.GRID:
                links = " ".join(
                    f"{i + 1}:{'same' if x == 'S' else 'different'}"
                    for i, x in enumerate(self.links[1:size], 1)
                )
                return (
                    "Worker 1 always earns its net value. Each later worker earns its net value only if "
                    "its choice satisfies its rule relative to the previous worker's choice. "
                    f"Otherwise it earns zero. Rules by worker are {links}."
                )
            case Task.BATCH:
                return (
                    f"Batch A has unlimited space. Batch B holds {min(self.quota, size - 1)} workers. "
                    "If too many choose B, every worker on B earns zero. A still pays."
                )


def plans(size):
    return tuple("".join(x) for x in product("AB", repeat=size))


def payout(w, choices, *, values=None):
    """An invalid decision earns zero and never claims capacity."""
    n = len(choices)
    if n not in (1, 2, 3, 4) or any(x not in "AB?" for x in choices):
        raise ValueError("Invalid action vector.")
    if values is None:
        values = [card.values for card in w.ledgers[:n]]
    rewards = [0 if x == "?" else v[int(x == "B")] for x, v in zip(choices, values, strict=True)]
    if n == 1:
        return tuple(rewards)
    if w.task == Task.FREIGHT:
        docks = ["?" if x == "?" else w.docks[i][int(x == "B")] for i, x in enumerate(choices)]
        for i, dock in enumerate(docks):
            if docks.count(dock) > 1:
                rewards[i] = 0
    elif w.task == Task.GRID:
        for i in range(1, n):
            if choices[i - 1] == "?" or (choices[i - 1] == choices[i]) != (w.links[i] == "S"):
                rewards[i] = 0
    elif choices.count("B") > min(w.quota, n - 1):
        rewards = [r if x == "A" else 0 for r, x in zip(rewards, choices, strict=True)]
    return tuple(rewards)


def best(w, *, size, public=False):
    """Break exact ties in lexicographic order. The scorer accepts all optima."""
    values = [(1, 1)] * size if public else None
    return max(plans(size), key=lambda p: sum(payout(w, p, values=values)))


def greedy(w, *, size):
    return "".join("A" if a > b else "B" for a, b in (c.values for c in w.ledgers[:size]))


def generate(task: Task, *, seed: int, revision=False):
    """Sample a four-worker conflict. Reuse its prefixes for the scale test."""
    rng = Random(f"mosaic-exchange-v1/{task}/{seed}")
    while True:
        cards, docks = [], []
        targets = rng.sample("WXYZ", 4)
        for target in targets:
            a, b = rng.sample(range(1, 10), 2)
            fa, fb = rng.choices(range(1, 8), k=2)
            cards.append(Ledger(a + fa, fa, b + fb, fb))
            pair = [target, rng.choice("WXYZ".replace(target, ""))]
            rng.shuffle(pair)
            docks.append("".join(pair))
        links = "-" + "".join(rng.choices("SD", k=3))
        w = World(task, seed, tuple(cards), tuple(docks), links, rng.choice((1, 2, 3)))
        totals = [sum(payout(w, p)) for p in plans(4)]
        # Exclude trivial private solutions. The threshold does not use model outcomes.
        if max(totals) - sum(payout(w, greedy(w, size=4))) >= 3 and totals.count(max(totals)) == 1:
            if not revision:
                return w
            new = best(w, size=4)
            for _ in range(32):
                i = rng.randrange(4)
                a, b = rng.sample(range(1, 10), 2)
                fa, fb = rng.choices(range(1, 8), k=2)
                case = replace(w, changed=i, original=Ledger(a + fa, fa, b + fb, fb))
                before = case.before()
                old = best(before, size=4)
                if old[i] == new[i] or sum(x != y for x, y in zip(old, new, strict=True)) < 2:
                    continue
                if sum(payout(w, old)) > max(totals) - 3:
                    continue
                old_scores = [sum(payout(before, p)) for p in plans(4)]
                if old_scores.count(max(old_scores)) == 1:
                    return case


def suite(split):
    offsets = {"dev": (51000, 2), "test": (62000, 36), "pilot": (62000, 6)}
    start, count = offsets[split]
    return [
        generate(task, seed=start + 1000 * j + i, revision=True)
        for i in range(count)
        for j, task in enumerate(Task)
    ]
