"""Evaluate frozen worker policies over every roster and report mask."""

import json
from dataclasses import asdict
from fractions import Fraction
from itertools import combinations, product
from math import comb
from pathlib import Path

import numpy as np

from mosaic.report import costs
from mosaic.run import OPTIONS
from .game import FRAMES, PODS, ROLES, WIDTH, State, schedule, states
from .run import SCHEMA, version

ROSTERS = np.array(list(product(range(2), repeat=WIDTH)), dtype=np.int16)
RATES = (0, 0.1, 0.25, 0.5, 1)
SPECIALIST = "Specialist"
LOCAL = "Group optimum"


def audit(path: Path):
    with path.open() as src:
        meta = json.loads(next(src))
        rows = [json.loads(line) for line in src]
    if meta["source"] != version() or meta["options"] != OPTIONS or meta["format"] != SCHEMA:
        raise ValueError(f"{path} has a different source or protocol.")
    policy = {}
    repeats = []
    for state, row in zip(schedule(), rows, strict=True):
        if row["state"] != asdict(state) or row["prompt"] != state.prompt():
            raise ValueError("A query does not match the frozen schedule.")
        if not (0 < row["input_tokens"] <= OPTIONS["num_ctx"]
                and 0 < row["output_tokens"] <= OPTIONS["num_predict"]
                and row["ms"] > 0 and row["server_ns"] > 0):
            raise ValueError("A query has invalid telemetry.")
        try:
            raw = json.loads(row["raw"])
        except json.JSONDecodeError:
            raw = None
        answer = raw if raw in SCHEMA["enum"] else "?"
        row["answer"] = answer
        if state in policy:
            repeats.append(policy[state] != answer)
        else:
            policy[state] = answer
    if set(policy) != set(states()) or len(repeats) != 40:
        raise ValueError("Incomplete decision table.")
    summary = costs(meta, rows)
    summary["repeat_changes"] = sum(repeats)
    for frame in FRAMES:
        pairs = [(policy[s], policy[State(frame, "B", s.size, s.same, s.rank)])
                 for s in policy if s.frame == frame and s.specialty == "A"]
        summary[frame + "_asymmetries"] = sum({a, b} != set(ROLES) for a, b in pairs)
    return policy, summary


def local_choice(s: State) -> str:
    a = s.same if s.specialty == "A" else s.size - s.same
    b = s.size - a
    candidates = []
    for i, j in product(range(a + 1), range(b + 1)):
        x, y = 2 * (a - i) + j, 2 * (b - j) + i
        candidates.append((Fraction(2 * x * y, x + y), -i - j, i, j))
    _, _, i, j = max(candidates)
    switches = i if s.specialty == "A" else j
    if s.rank <= s.same - switches:
        return s.specialty
    return "B" if s.specialty == "A" else "A"


def production(actions):
    # The first axis enumerates true rosters, the last axis enumerates seats.
    units = 1 + (actions == ROSTERS[:, None, :])
    x = (units * (actions == 0)).sum(axis=-1)
    y = (units * (actions == 1)).sum(axis=-1)
    return 2 * x * y / np.maximum(1, x + y)


CEILING = production(ROSTERS[None, :, :]).max(axis=1)


def views(size: int):
    reported = ROSTERS[:, None, :] ^ ROSTERS[None, :, :]
    shape = reported.shape
    same = np.empty(shape, dtype=np.int16)
    rank = np.empty_like(same)
    for seat in range(WIDTH):
        start = seat // size * size
        peers = reported[:, :, start:start + size] == ROSTERS[:, None, seat, None]
        peers[:, :, seat - start] = True
        same[:, :, seat] = peers.sum(axis=-1)
        rank[:, :, seat] = peers[:, :, :seat - start + 1].sum(axis=-1)
    return same, rank


def decisions(policy, *, frame, size, view):
    table = np.full((2, size + 1, size + 1), -1, dtype=np.int16)
    for state, answer in policy.items():
        if state.frame == frame and state.size == size:
            table[ROLES.index(state.specialty), state.same, state.rank] = "AB?".index(answer)
    same, rank = view
    actions = table[ROSTERS[:, None, :], same, rank]
    if np.any(actions < 0):
        raise ValueError("Missing decision for a reachable state.")
    return actions


def evaluate(policies):
    baselines = {
        SPECIALIST: {s: s.specialty for s in states()},
        LOCAL: {s: local_choice(s) for s in states()},
    }
    flip_counts = ROSTERS.sum(axis=1)
    weights = np.array([p ** flip_counts * (1 - p) ** (WIDTH - flip_counts) for p in RATES])
    shifted = np.array([1 / (9 * comb(WIDTH, int(n))) for n in flip_counts])
    rows, full = [], {}
    for size in PODS:
        view = views(size)
        for name, policy in {**policies, **baselines}.items():
            for frame in FRAMES:
                actions = decisions(policy, frame=frame, size=size, view=view)
                if size == WIDTH:
                    full[name, frame] = actions[:, 0]
                scores = 100 * production(actions) / CEILING[:, None]
                by_roster = scores @ weights.T
                for j, rate in enumerate(RATES):
                    rows.append(dict(model=name, frame=frame, group=size, flip_probability=rate,
                                     uniform_rosters=round(float(by_roster[:, j].mean()), 8),
                                     uniform_counts=round(float(shifted @ by_roster[:, j]), 8)))
    mixtures = []
    assignments = ROSTERS[flip_counts == WIDTH // 2].astype(bool)
    for left, right in combinations(policies, 2):
        for frame in FRAMES:
            actions = np.where(assignments[None, :, :], full[left, frame][:, None, :],
                               full[right, frame][:, None, :])
            scores = 100 * production(actions) / CEILING[:, None]
            for seats, avg in zip(assignments, scores.mean(axis=0), strict=True):
                mixtures.append(dict(left=left, right=right, frame=frame,
                                     left_seats="".join(str(i + 1) for i in np.flatnonzero(seats)),
                                     score=round(float(avg), 8)))
    return rows, mixtures
