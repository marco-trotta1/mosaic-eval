"""Collect distinct requests and replay the complete three-round tree."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
import json
from pathlib import Path
import platform

from mosaic.run import digest
from .clients import WEIGHTS, HOSTS, hosted, local, settings, valid
from .protocol import SYSTEM, parse, schedule
from .world import suite


def version():
    return digest(
        "".join(
            Path(__file__).with_name(f + ".py").read_text() for f in ("world", "protocol", "clients", "run")
        )
    )


def header(name, split):
    worlds = suite(split)
    return dict(
        version=version(),
        split=split,
        client=name,
        settings=settings(name),
        system=SYSTEM + (" Use at most 256 reasoning tokens per reply." if name in HOSTS else ""),
        worlds=digest(json.dumps([asdict(w) for w in worlds], sort_keys=True)),
        python=platform.python_version(),
    )


def study(path, *, name, split, ask=None, workers=1):
    meta = header(name, split)
    if ask and not path.exists():
        path.parent.mkdir(exist_ok=True, parents=True)
        with path.open("x") as dst:
            print(json.dumps(meta), file=dst)
    rows = {}
    with path.open() as src:
        saved = json.loads(next(src))
        if not ask:
            meta["python"] = saved["python"]
        if meta != saved:
            raise ValueError("Changed protocol, worlds or client.")
        for line in src:
            row = json.loads(line)
            valid(row, name)
            if row["key"] in rows:
                raise ValueError("Duplicate turn.")
            rows[row["key"]] = row
    used = set()
    cases = []
    with ThreadPoolExecutor(workers) as pool:

        def batch(turns):
            pending = [q for q in turns if q.key not in rows]
            if pending:
                if ask is None:
                    raise ValueError(f"Missing turn {pending[0].key}.")
                futures = {pool.submit(ask, q): q for q in pending}
                with path.open("a") as dst:
                    for f in as_completed(futures):
                        q = futures[f]
                        row = dict(key=q.key, prompt=q.prompt, fingerprint=q.fingerprint, **f.result())
                        valid(row, name)
                        print(json.dumps(row), file=dst, flush=True)
                        rows[q.key] = row
            answers = []
            for q in turns:
                row = rows[q.key]
                if q.key in used or q.prompt != row["prompt"] or q.fingerprint != row["fingerprint"]:
                    raise ValueError(f"Changed or repeated request {q.key}.")
                used.add(q.key)
                stop = row["stop"] if row["reasoning"] <= 256 else "budget"
                answers.append(parse(row["raw"], stage=q.stage, size=q.size, stop=stop))
            return tuple(answers)

        for i, w in enumerate(suite(split), 1):
            cases.append((w, schedule(w, batch)))
            if ask:
                print(name, split, i, w.key, len(used), "calls", flush=True)
    if used != rows.keys():
        raise ValueError("Unused requests.")
    return cases, rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("name", choices=(*WEIGHTS, *HOSTS))
    cli.add_argument("--split", choices=("dev", "test", "pilot"), default="dev")
    cli.add_argument("--workers", type=int, choices=range(1, 9), default=4)
    cli.add_argument("--port", type=int, default=11446)
    cli.add_argument("--folder", type=Path, default=Path("scratch/exchange"))
    args = cli.parse_args()
    ask = local(args.name, args.port) if args.name in WEIGHTS else hosted(args.name)
    study(
        args.folder / f"{args.name}-{args.split}.jsonl",
        name=args.name,
        split=args.split,
        ask=ask,
        workers=args.workers,
    )
