"""Use the common system prompt and answer schema with the frozen Ollama weights."""

import argparse
import json
from pathlib import Path
import platform
from time import perf_counter
from urllib.request import Request, urlopen

from frontier.protocol import LOCAL, SEEDS, validate
from frontier.run import Log
from frontier.subscription import attach
from mosaic.run import OPTIONS, source_id
from .run import BUDGETS, PRIMARY, SCHEMA, SYSTEM, schedule

LOCAL_OPTIONS = {**OPTIONS, "num_predict": 256}


def settings(name):
    with Path("results", name + ".jsonl").open() as src:
        ref = json.loads(next(src))
    return dict(model="ollama/" + ref["model"], endpoint="Ollama", python=platform.python_version(),
                weights=ref["weights"], quantization=ref["quantization"], think_false=ref["think_false"],
                options=LOCAL_OPTIONS, system=SYSTEM, schema=SCHEMA, client_version=ref["ollama"],
                seeds=list(SEEDS), mosaic=source_id(), primary=PRIMARY, budgets=list(BUDGETS),
                protocol="mosaic-controlled-1", cost_basis="local API")


def collect(name, *, folder, port, workers):
    def api(route, data=None):
        body = None if data is None else json.dumps(data).encode()
        req = Request(f"http://127.0.0.1:{port}/api/{route}", body, {"Content-Type": "application/json"})
        with urlopen(req, timeout=180) as response:
            return json.load(response)

    meta = settings(name)
    model = meta["model"].split("/")[1]
    installed = {item["name"]: item["digest"] for item in api("tags")["models"]}
    if installed.get(model) != meta["weights"] or api("version")["version"] != meta["client_version"]:
        raise ValueError(f"The server version or weights changed for {model}.")

    def ask(q):
        data = dict(model=model, stream=False, format=SCHEMA, options=LOCAL_OPTIONS,
                    messages=[dict(role="system", content=SYSTEM), dict(role="user", content=q.prompt)])
        if meta["think_false"]:
            data["think"] = False
        start = perf_counter()
        r = api("chat", data)
        if r["model"] != model or r["message"].get("thinking"):
            raise ValueError("Unexpected local model or reasoning output.")
        row = dict(block=q.block, prompt=q.prompt, raw=r["message"]["content"], reported_model=r["model"],
                   stop=r["done_reason"], at=r["created_at"], ms=round((perf_counter()-start)*1000, 3),
                   input_tokens=r["prompt_eval_count"], output_tokens=r["eval_count"],
                   thinking=0, usd="0")
        validate(row, model=meta["model"])
        return row

    folder.mkdir(exist_ok=True, parents=True)
    log = Log(folder / f"{name}.jsonl", name=name, client=meta, create=True)
    attach(log, ask=ask, workers=workers)
    schedule(log, show=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", choices=LOCAL, nargs="+", default=LOCAL)
    parser.add_argument("--folder", type=Path, default=Path("scratch/controlled"))
    parser.add_argument("--port", type=int, default=11443)
    parser.add_argument("--workers", type=int, choices=range(1, 5), default=4)
    args = parser.parse_args()
    for short in args.models:
        collect(short, folder=args.folder, port=args.port, workers=args.workers)
