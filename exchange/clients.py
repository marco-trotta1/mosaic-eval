"""Only the collection command opens network connections. Replay uses the saved rows."""

from datetime import datetime
import json
from time import perf_counter
from urllib.request import Request, urlopen

from frontier import astra, subscription
from .protocol import SYSTEM

WEIGHTS = {
    "llama": ("llama3.2:3b", "a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72"),
    "qwen": ("qwen3.5:4b", "7f3251fa6878a78a606bcb3c074283306e5ad2ea411a7774a9dd98a4bc7f2d13"),
}
HOSTS = {"astra": astra.MODEL, "fable": subscription.MODEL}
OPTIONS = dict(temperature=0, seed=2718, num_ctx=2048, num_predict=64)
VERSIONS = {"astra": "codex-cli 0.180.0", "fable": "2.1.337 (Claude Code)"}


def settings(name):
    if name in WEIGHTS:
        tag, digest = WEIGHTS[name]
        return dict(
            model=tag, weights=digest, version="0.40.22", options=OPTIONS, think_false=name == "qwen"
        )
    return dict(model=HOSTS[name], version=VERSIONS[name], effort="low", reasoning_admission=256)


def valid(row, name):
    if row["model"] != settings(name)["model"] or row["stop"] not in (
        "stop",
        "length",
        "tool",
        "budget",
        "refusal",
    ):
        raise ValueError("Unexpected model or stop.")
    if not isinstance(row["raw"], str) or not datetime.fromisoformat(row["at"]).tzinfo:
        raise ValueError("Invalid response.")
    if any(type(row[k]) is not int for k in ("input", "output", "reasoning")):
        raise ValueError("Missing token counters.")
    if not (
        0 <= row["reasoning"] <= row["output"]
        and row["input"] > 0
        and 0 < row["ms"] < 1e7
        and 0 <= float(row["usd"]) < 100
    ):
        raise ValueError("Invalid usage.")
    if name in WEIGHTS and (
        row["reasoning"]
        or row["output"] > OPTIONS["num_predict"]
        or row["input"] >= OPTIONS["num_ctx"]
        or row["usd"] != "0"
    ):
        raise ValueError("Local call exceeds its protocol.")


def local(name, port):
    def api(resource, data=None):
        body = json.dumps(data).encode() if data else None
        req = Request(f"http://127.0.0.1:{port}/api/{resource}", body, {"Content-Type": "application/json"})
        with urlopen(req, timeout=180) as response:
            return json.load(response)

    meta = settings(name)
    weights = {m["name"]: m["digest"] for m in api("tags")["models"]}
    if weights.get(meta["model"]) != meta["weights"] or api("version")["version"] != meta["version"]:
        raise ValueError("Check local weights and server version.")

    def ask(turn):
        data = dict(
            model=meta["model"],
            stream=False,
            format=turn.contract,
            options=OPTIONS,
            messages=[dict(role="system", content=SYSTEM), dict(role="user", content=turn.prompt)],
        )
        if meta["think_false"]:
            data["think"] = False
        start = perf_counter()
        r = api("chat", data)
        if r["message"].get("thinking"):
            raise ValueError("Unexpected reasoning stream. Do not store it.")
        return dict(
            model=r["model"],
            raw=r["message"]["content"],
            stop=r["done_reason"],
            at=r["created_at"],
            ms=round((perf_counter() - start) * 1000, 3),
            input=r["prompt_eval_count"],
            output=r["eval_count"],
            reasoning=0,
            usd="0",
        )

    return ask


def hosted(name):
    client, _ = subscription.connect(name)
    if client["client_version"] != VERSIONS[name]:
        raise ValueError("Use the pinned client version.")
    system = SYSTEM + " Use at most 256 reasoning tokens per reply."

    def ask(turn):
        from frontier.protocol import Query
        from controlled.run import request
        from functools import partial

        if name == "astra":
            send = partial(astra.completion, system=system, schema=turn.contract)
        else:
            flags = list(subscription.FLAGS)
            flags[flags.index("--system-prompt") + 1] = system
            send = partial(
                subscription.completion,
                flags=flags + ["--json-schema", json.dumps(turn.contract)],
                structured=True,
            )
        r = request(Query("exchange", turn.prompt), ask=send)
        if name == "fable" and r["stop"] == "stop" and r["structured"] != json.loads(r["raw"]):
            raise ValueError("Claude structured value differs from text.")
        return dict(
            model=r["reported_model"],
            raw=r["raw"],
            stop=r["stop"],
            at=r["at"],
            ms=r["ms"],
            input=r["input_tokens"],
            output=r["output_tokens"],
            reasoning=r["thinking"],
            usd=r["usd"],
            reconnects=r.get("reconnects", 0),
            timeouts=r.get("timeouts", 0),
        )

    return ask
