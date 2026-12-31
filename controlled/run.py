"""Collect and replay the 16-seed experiment with the same answer contract."""

import argparse
from functools import partial
import json
from pathlib import Path
from typing import Literal
from subprocess import TimeoutExpired
from time import perf_counter

from frontier import astra, subscription
from frontier.protocol import LETTERS, SEEDS, Query, pilot
from frontier.run import Log

PRIMARY = 256
BUDGETS = (PRIMARY, None, 512, 128, 32, 0)
SYSTEM = ("Answer immediately. Make one choice using the required answer field. "
          "Use at most 256 reasoning tokens. Do not use external tools. Do not provide an explanation.")
SCHEMA = {"type": "object", "properties": {"answer": {"type": "string", "enum": list(LETTERS)}},
          "required": ["answer"], "additionalProperties": False}
CONTROLS = [Query("control", f"Return only the letter {x}.") for x in "AH"]
HOSTED = ("astra", "fable")
VERSIONS = {"astra": "codex-cli 0.180.0", "fable": "2.1.337 (Claude Code)"}


def settings(name: Literal["astra", "fable"]):
    if name == "astra":
        options = astra.client(VERSIONS[name])
        ask = partial(astra.completion, system=SYSTEM, schema=SCHEMA)
    else:
        options = subscription.client(VERSIONS[name])
        flags = list(subscription.FLAGS)
        flags[flags.index("--system-prompt") + 1] = SYSTEM
        options["options"] = flags
        ask = partial(subscription.completion, flags=flags + ["--json-schema", json.dumps(SCHEMA)], structured=True)
    options.update(protocol="mosaic-controlled-1", system=SYSTEM, schema=SCHEMA,
                   primary=PRIMARY, budgets=list(BUDGETS), suffix="", factory=None)
    return options, ask


def decode(row, *, budget, alphabet=LETTERS):
    used = row["thinking"]
    if type(used) is not int or not 0 <= used <= row["output_tokens"]:
        raise ValueError("The reported reasoning count is missing or inconsistent.")
    if row["stop"] != "stop" or (budget is not None and used > budget):
        return "?"
    try:
        fields = json.loads(row["raw"], object_pairs_hook=tuple)
    except json.JSONDecodeError:
        return "?"
    for letter in alphabet:
        if fields == (("answer", letter),) and row.get("structured", {"answer": letter}) == {"answer": letter}:
            return letter
    return "?"


def schedule(log, *, show=False, checkpoints=None):
    log(CONTROLS)
    if "".join(decode(log.rows[q.key], budget=PRIMARY) for q in CONTROLS) != "AH":
        raise ValueError("A format control failed. Inspect the raw replies.")
    results = {}
    for budget in BUDGETS:
        trials = []
        for seed in SEEDS:
            trials.extend(pilot(seed, model=log.model, resolve=log, parse=partial(decode, budget=budget)))
            if show:
                print(log.model, budget, seed, len(log.rows), "calls", flush=True)
        results[budget] = trials
        if checkpoints is not None:
            checkpoints[budget] = set(log.used)
    if log.used != log.rows.keys():
        raise ValueError("The schedule does not use every recorded prompt.")
    return results


def request(q, *, ask):
    start = perf_counter()
    try:
        return ask(q)
    except TimeoutExpired as exc:
        if b"final_answer" in (exc.output or b"") or b"structured_output" in (exc.output or b""):
            raise
    row = ask(q)
    row.update(timeouts=1, ms=round((perf_counter() - start) * 1000, 3))
    return row


def collect(name, *, folder, workers):
    options, ask = settings(name)
    installed, _ = subscription.connect(name)
    if installed["client_version"] != options["client_version"]:
        raise SystemExit("Use the client version recorded in the protocol.")
    folder.mkdir(exist_ok=True, parents=True)
    log = Log(folder / f"{name}.jsonl", name=name, client=options, create=True)
    subscription.attach(log, ask=partial(request, ask=ask), workers=workers)
    schedule(log, show=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=HOSTED)
    parser.add_argument("--folder", type=Path, default=Path("scratch/controlled"))
    parser.add_argument("--workers", type=int, choices=range(1, 9), default=6)
    args = parser.parse_args()
    collect(args.model, folder=args.folder, workers=args.workers)
