"""Evaluate one new participant. Keep test identifiers and scores outside the model prompt."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime, UTC
import json
from pathlib import Path
from statistics import median
from time import perf_counter
from urllib.request import Request, urlopen

from .analysis import summarize, estimates, screen
from .clients import OPTIONS
from .diagnostics import envelope
from .protocol import SYSTEM, Arm, parse, schedule
from .run import version
from .world import Task, generate, suite


@dataclass(frozen=True)
class Reply:
    text: str
    input_tokens: int
    output_tokens: int
    stop: str = "stop"


def worlds(first_seed, count):
    if first_seed is None:
        return suite("test")[: 3 * count]
    if not 100000 <= first_seed < 2**53:
        raise ValueError("Choose a fresh start of at least 100000.")
    return [
        generate(t, seed=first_seed + 3 * i + j, revision=True)
        for i in range(count)
        for j, t in enumerate(Task)
    ]


def ollama(tag, port, disable_thinking):
    def call(route, data=None):
        body = json.dumps(data).encode() if data else None
        request = Request(f"http://127.0.0.1:{port}/api/{route}", body, {"Content-Type": "application/json"})
        with urlopen(request, timeout=180) as response:
            return json.load(response)

    matches = [r for r in call("tags")["models"] if r["name"] == tag]
    if len(matches) != 1:
        raise ValueError("Specify the complete installed Ollama tag. The runner never pulls weights.")

    def player(system, prompt, schema):
        data = dict(
            model=tag,
            options=OPTIONS,
            format=schema,
            stream=False,
            messages=[dict(role="system", content=system), dict(role="user", content=prompt)],
        )
        if disable_thinking:
            data["think"] = False
        result = call("chat", data)
        if result["model"] != tag or result["message"].get("thinking"):
            raise ValueError("Check the model tag and disable thinking for this protocol.")
        return Reply(
            result["message"]["content"],
            result["prompt_eval_count"],
            result["eval_count"],
            result["done_reason"],
        )

    return dict(
        model=tag,
        digest=matches[0]["digest"],
        ollama=call("version")["version"],
        think_false=disable_thinking,
    ), player


def evaluate(path, *, player=None, identity=None, count=36, first_seed=None, workers=1):
    """The player receives only the system message, private turn and answer schema."""
    if not 1 <= count <= 36 or not 1 <= workers <= 4:
        raise ValueError("Use 1 to 36 cases per task and 1 to 4 concurrent requests.")
    if player is not None:
        if not identity:
            raise ValueError("Record the model and its version before collecting.")
        header = dict(
            source=version(), identity=identity, options=OPTIONS, first_seed=first_seed, count=count
        )
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("x") as log:
                print(json.dumps(header), file=log)
    saved = {}
    with path.open() as log:
        info = json.loads(next(log))
        if info["source"] != version() or info["options"] != OPTIONS or (player and header != info):
            raise ValueError("Participant or protocol mismatch.")
        if type(info["count"]) is not int or not 1 <= info["count"] <= 36:
            raise ValueError("Invalid case count.")
        for line in log:
            row = json.loads(line)
            if row["key"] in saved:
                raise ValueError("Duplicate turn.")
            saved[row["key"]] = row

    def send(turn):
        start = perf_counter()
        response = player(SYSTEM, turn.prompt, turn.contract)
        return dict(
            key=turn.key,
            fingerprint=turn.fingerprint,
            prompt=turn.prompt,
            raw=response.text,
            stop=response.stop,
            input=response.input_tokens,
            output=response.output_tokens,
            ms=round((perf_counter() - start) * 1000, 3),
            at=datetime.now(UTC).isoformat(),
        )

    seen = set()
    rows = []
    actions = []
    missing_private = 0
    with ThreadPoolExecutor(workers) as pool:

        def batch(turns):
            missing = [t for t in turns if t.key not in saved]
            if missing:
                if player is None:
                    raise ValueError(f"The log lacks {missing[0].key}.")
                with path.open("a") as log:
                    for job in as_completed([pool.submit(send, t) for t in missing]):
                        r = job.result()
                        print(json.dumps(r), file=log, flush=True)
                        saved[r["key"]] = r
            answers = []
            for t in turns:
                r = saved[t.key]
                if (
                    t.key in seen
                    or r["fingerprint"] != t.fingerprint
                    or r["prompt"] != t.prompt
                    or not isinstance(r["raw"], str)
                    or r["stop"] not in ("stop", "length", "refusal")
                    or type(r["input"]) is not int
                    or type(r["output"]) is not int
                    or not (0 < r["input"] < 2048 and 0 <= r["output"] <= 64 and 0 < r["ms"] < 1e7)
                ):
                    raise ValueError(f"Invalid response or history at {t.key}.")
                seen.add(t.key)
                answers.append(parse(r["raw"], stage=t.stage, size=t.size, stop=r["stop"]))
            return tuple(answers)

        for w in worlds(info["first_seed"], info["count"]):
            tree = schedule(w, batch)
            live = tree[4, Arm.LIVE][2]
            private = tree[4, Arm.PRIVATE][2]
            lo, hi = envelope(w, live)
            _, private_hi = envelope(w, private)
            rows.append(
                dict(
                    case=w.key,
                    task=w.task,
                    **summarize(w, tree),
                    min_live=lo,
                    max_live=hi,
                    worst_complete_gain=lo - private_hi,
                )
            )
            actions.extend(live)
            missing_private += private.count("?")
    if seen != saved.keys():
        raise ValueError("The log contains unexpected turns.")
    stats = estimates(rows)
    return dict(
        participant=info["identity"],
        cases=len(rows),
        calls=len(seen),
        median_ms=median(r["ms"] for r in saved.values()),
        statistics=stats,
        quality=dict(
            live_slots=len(actions),
            missing_live=actions.count("?"),
            missing_private=missing_private,
            worst_complete_live=stats["min_live"][0],
            best_complete_live=stats["max_live"][0],
            above_complete_optimum=sum(r["live"] > 100 for r in rows),
        ),
        checks=screen(stats, actions) if len(rows) == 108 else None,
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("path", type=Path)
    p.add_argument("--model", help="Omit the model for offline replay.")
    p.add_argument("--first-seed", type=int)
    p.add_argument("--per-task", type=int, default=36)
    p.add_argument("--port", type=int, default=11434)
    p.add_argument("--workers", type=int, default=1)
    p.add_argument("--disable-thinking", action="store_true")
    args = p.parse_args()
    if args.model:
        identity, player = ollama(args.model, args.port, args.disable_thinking)
        result = evaluate(
            args.path,
            player=player,
            identity=identity,
            workers=args.workers,
            count=args.per_task,
            first_seed=args.first_seed,
        )
    else:
        result = evaluate(args.path)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
