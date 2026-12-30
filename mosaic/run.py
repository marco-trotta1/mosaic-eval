"""Collect a resumable, content-addressed log from local Ollama."""

import argparse
import hashlib
import json
import platform
from pathlib import Path
from time import perf_counter
from urllib.request import Request, urlopen

from .tasks import (
    LETTERS, SEEDS, SIZES, Channel, Task, act_prompt, generate, guidance, send_prompt, view,
)

OPTIONS = {"temperature": 0, "num_predict": 8, "num_ctx": 2048, "seed": 2718}
FORMAT = {"type": "string", "enum": list(LETTERS)}


def digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def source_id() -> str:
    return digest("".join(Path(__file__).with_name(p).read_text() for p in ("tasks.py", "run.py")))


def collect(*, seeds: list[int], ask):
    for seed in seeds:
        for task in Task:
            world = generate(task=task, seed=seed)
            sent = "".join(ask(send_prompt(world, worker=i)) for i in range(max(SIZES)))
            for size in SIZES:
                guide = guidance(world, size=size)
                for channel in Channel:
                    for i in range(size):
                        board = view(channel=channel, worker=i, sent=sent[:size], guide=guide)
                        ask(act_prompt(world, worker=i, board=board))
        yield seed


def run(*, host: str, model: str, path: Path, seeds: list[int]):
    def api(route: str, data=None):
        payload = None if data is None else json.dumps(data).encode()
        request = Request(f"http://127.0.0.1:{host}/api/{route}", payload,
                          {"Content-Type": "application/json"})
        with urlopen(request, timeout=180) as response:
            return json.load(response)

    installed = {item["name"]: item for item in api("tags")["models"]}
    if model not in installed:
        raise SystemExit(f"Install {model} in Ollama first.")
    info = installed[model]
    think = "thinking" in info.get("capabilities", [])
    metadata = dict(model=model, weights=info["digest"], ollama=api("version")["version"],
                    python=platform.python_version(), machine=platform.machine(),
                    quantization=info["details"]["quantization_level"], think_false=think,
                    seeds=seeds, options=OPTIONS, format=FORMAT, source=source_id())
    path.parent.mkdir(parents=True, exist_ok=True)
    cache = {}
    if path.exists():
        with path.open() as src:
            if json.loads(next(src)) != metadata:
                raise SystemExit("The run settings changed. Use a new log.")
            for line in src:
                row = json.loads(line)
                cache[digest(row["prompt"])] = row["answer"]
    else:
        path.write_text(json.dumps(metadata) + "\n")

    with path.open("a") as out:
        def ask(prompt: str) -> str:
            key = digest(prompt)
            if key in cache:
                return cache[key]
            data = dict(model=model, stream=False, messages=[dict(role="user", content=prompt)],
                        options=OPTIONS, format=FORMAT, keep_alive="15m")
            if think:
                data["think"] = False
            start = perf_counter()
            result = api("chat", data)
            elapsed_ms = round((perf_counter() - start) * 1000, 3)
            raw = result["message"]["content"]
            try:
                choice = json.loads(raw)
            except json.JSONDecodeError:
                choice = None
            answer = choice if choice in FORMAT["enum"] else "?"
            row = dict(prompt=prompt, answer=answer, raw=raw, at=result["created_at"],
                       input_tokens=result["prompt_eval_count"], output_tokens=result["eval_count"],
                       ms=elapsed_ms, server_ns=result["total_duration"], load_ns=result["load_duration"],
                       stop=result["done_reason"])
            print(json.dumps(row), file=out, flush=True)
            cache[key] = answer
            return answer

        for seed in collect(seeds=seeds, ask=ask):
            print(model, seed, len(cache), "unique calls", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model")
    parser.add_argument("log", type=Path)
    parser.add_argument("--port", type=int, default=11434)
    parser.add_argument("--seeds", type=int, nargs="+", default=list(SEEDS))
    args = parser.parse_args()
    if len(set(args.seeds)) != len(args.seeds):
        parser.error("Use each seed once.")
    run(host=str(args.port), model=args.model, path=args.log, seeds=args.seeds)
