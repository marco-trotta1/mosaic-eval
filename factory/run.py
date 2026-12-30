"""Collect the complete decision table and its repeat checks."""

import argparse
import json
import platform
from dataclasses import asdict
from pathlib import Path
from time import perf_counter
from urllib.request import Request, urlopen

from mosaic.run import OPTIONS, digest
from .game import ROLES, schedule

SCHEMA = {"type": "string", "enum": list(ROLES)}


def version():
    return digest("".join(Path(__file__).with_name(p).read_text() for p in ("game.py", "run.py")))


def collect(*, model: str, port: int, path: Path):
    def api(route, data=None):
        payload = json.dumps(data).encode() if data is not None else None
        req = Request(f"http://127.0.0.1:{port}/api/{route}", payload, {"Content-Type": "application/json"})
        with urlopen(req, timeout=180) as response:
            return json.load(response)

    info = next((item for item in api("tags")["models"] if item["name"] == model), None)
    if not info:
        raise SystemExit(f"Install {model} first.")
    think = "thinking" in info.get("capabilities", [])
    metadata = dict(model=model, weights=info["digest"], ollama=api("version")["version"],
                    python=platform.python_version(), quantization=info["details"]["quantization_level"],
                    think_false=think, options=OPTIONS, format=SCHEMA, source=version())
    path.parent.mkdir(parents=True, exist_ok=True)
    completed = 0
    queries = schedule()
    if path.exists():
        with path.open() as src:
            if json.loads(next(src)) != metadata:
                raise SystemExit("Use a new log for different settings.")
            for line in src:
                if json.loads(line)["prompt"] != queries[completed].prompt():
                    raise SystemExit("The saved prompts do not match this schedule.")
                completed += 1
    else:
        path.write_text(json.dumps(metadata) + "\n")

    with path.open("a") as dst:
        for index, state in enumerate(queries[completed:], completed + 1):
            prompt = state.prompt()
            data = dict(model=model, messages=[dict(role="user", content=prompt)],
                        options=OPTIONS, format=SCHEMA, stream=False, keep_alive="15m")
            if think:
                data["think"] = False
            start = perf_counter()
            result = api("chat", data)
            row = dict(state=asdict(state), prompt=prompt, raw=result["message"]["content"],
                       at=result["created_at"], input_tokens=result["prompt_eval_count"],
                       output_tokens=result["eval_count"], ms=round((perf_counter() - start) * 1000, 3),
                       server_ns=result["total_duration"], load_ns=result["load_duration"],
                       stop=result["done_reason"])
            print(json.dumps(row), file=dst, flush=True)
            if index % 40 == 0:
                print(model, index, "of", len(queries), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model")
    parser.add_argument("log", type=Path)
    parser.add_argument("--port", type=int, default=11434)
    args = parser.parse_args()
    collect(model=args.model, path=args.log, port=args.port)
