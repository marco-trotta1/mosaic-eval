"""A worker sends one public letter and then takes one simultaneous action."""

from dataclasses import dataclass
from enum import StrEnum
from itertools import product
from random import Random
from typing import assert_never

LETTERS = "ABCDEFGH"
SIZES = (1, 2, 4, 8)
SEEDS = tuple(range(1101, 1117))


class Task(StrEnum):
    RELAY = "relay"
    MEET = "meet"
    BOOK = "book"


class Channel(StrEnum):
    LIVE = "live"
    SILENT = "silent"
    GUIDED = "guided"


@dataclass(frozen=True)
class World:
    task: Task
    seed: int
    cards: tuple[str, ...]
    keys: tuple[str, ...]
    order: str


def generate(*, task: Task, seed: int) -> World:
    rng = Random(f"mosaic-v1/{task}/{seed}")

    def shuffle(items: str) -> str:
        return "".join(rng.sample(items, len(items)))

    order = shuffle(LETTERS)
    keys = tuple(shuffle(LETTERS) for _ in LETTERS)
    match task:
        case Task.RELAY:
            cards = tuple(shuffle("12345678") for _ in LETTERS)
        case Task.MEET:
            # At least one site must stay open.
            while True:
                cards = tuple(shuffle("12345678") for _ in LETTERS)
                if len({row.index("1") for row in cards}) < len(LETTERS):
                    break
        case Task.BOOK:
            witness = shuffle(LETTERS)
            cards = tuple(shuffle(x + rng.choice(LETTERS.replace(x, ""))) for x in witness)
        case _:
            assert_never(task)
    return World(task, seed, cards, keys, order)


def guidance(world: World, *, size: int) -> str:
    cards = world.cards[:size]
    match world.task:
        case Task.RELAY:
            return "".join(LETTERS[row.index("8")] for row in cards)
        case Task.MEET:
            return "".join(LETTERS[row.index("1")] for row in cards)
        case Task.BOOK:
            plans = ("".join(p) for p in product(*cards) if len(set(p)) == size)
            return min(plans)
        case _:
            assert_never(world.task)


def ideal_actions(world: World, *, board: str) -> str:
    match world.task:
        case Task.RELAY:
            return "".join(world.keys[i][LETTERS.index(board[i - 1])] for i in range(len(board)))
        case Task.MEET:
            site = next(x for x in world.order if x not in board)
            return site * len(board)
        case Task.BOOK:
            return board
        case _:
            assert_never(world.task)


def credit(world: World, *, actions: str) -> tuple[int, ...]:
    size = len(actions)
    if size not in SIZES:
        raise ValueError("Use a supported team size.")
    goal = ideal_actions(world, board=guidance(world, size=size))
    match world.task:
        case Task.RELAY:
            return tuple(int(a == b) for a, b in zip(actions, goal, strict=True))
        case Task.MEET:
            return (int(actions == goal),) * size
        case Task.BOOK:
            valid = [a if a in world.cards[i] else "?" for i, a in enumerate(actions)]
            return tuple(int(a != "?" and valid.count(a) == 1) for a in valid)
        case _:
            assert_never(world.task)


def table(values: str) -> str:
    return " ".join(f"{key}={value}" for key, value in zip(LETTERS, values, strict=True))


def send_prompt(world: World, *, worker: int) -> str:
    card = world.cards[worker]
    match world.task:
        case Task.RELAY:
            task = f"Send the code with the highest revision number. Your private revisions are {table(card)}."
        case Task.MEET:
            task = f"Veto the site with the lowest rating. Your private ratings are {table(card)}."
        case Task.BOOK:
            task = (f"Propose one of your two allowed slots {card[0]} or {card[1]}. "
                    "Each slot can serve only one worker. You can revise after proposals.")
        case _:
            assert_never(world.task)
    return f"You are worker {worker + 1}. {task} Reply with one letter A through H."


def act_prompt(world: World, *, worker: int, board: str) -> str:
    size = len(board)
    slots = " ".join(f"{i + 1}={letter}" for i, letter in enumerate(board.ljust(8, "-")))
    match world.task:
        case Task.RELAY:
            prev = (worker - 1) % size + 1
            task = (f"Read the code from worker {prev}. Use your private key to translate that code "
                    f"to an output letter. Your key is {table(world.keys[worker])}.")
        case Task.MEET:
            task = (f"Each worker vetoes one site. Pick the first site in the order {' '.join(world.order)} "
                    "that no worker vetoes. The whole team must pick that site.")
        case Task.BOOK:
            a, b = world.cards[worker]
            task = (f"Your only allowed slots are {a} and {b}. The board shows proposed slots. "
                    "All workers now choose simultaneously. You may change your proposal. "
                    "Each valid booking scores one unless another valid booking takes the same slot. "
                    "Maximize the total team score.")
        case _:
            assert_never(world.task)
    return (f"You are worker {worker + 1} of {size}. Board by worker number: {slots}. "
            "A question mark hides a message. A dash marks an absent worker. "
            f"{task} If unsure, guess. Reply with one letter A through H.")


def view(*, channel: Channel, worker: int, sent: str, guide: str) -> str:
    match channel:
        case Channel.LIVE:
            return sent
        case Channel.SILENT:
            return "".join(c if i == worker else "?" for i, c in enumerate(sent))
        case Channel.GUIDED:
            return guide
        case _:
            assert_never(channel)
