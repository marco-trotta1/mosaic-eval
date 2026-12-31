"""Collect one-turn responses from the subscription clients."""

from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from datetime import UTC, datetime
from decimal import Decimal
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter

from . import astra, carbon
from .protocol import MODELS, SEEDS, Query, factory_queries, pilot, validate
from .run import Log

MODEL = "claude-fable-5-2"
FLAGS = ["--print", "--safe-mode", "--model", MODEL, "--tools", "", "--strict-mcp-config",
         "--disable-slash-commands", "--no-session-persistence", "--system-prompt",
         "Follow the user's instructions.", "--effort", "low", "--output-format", "json",
         "--max-budget-usd", "0.50"]


def client(version):
    return dict(endpoint="Claude Max", options=FLAGS, client_version=version, cost_basis="list")


def completion(q, *, flags=FLAGS, structured=False):
    with TemporaryDirectory() as tmp:
        start = perf_counter()
        proc = subprocess.run(["claude", *flags, q.prompt], cwd=tmp, capture_output=True, timeout=180)
        elapsed = round((perf_counter() - start) * 1000, 3)
    if not proc.stdout:
        raise RuntimeError(f"The client stopped without a result. Exit code {proc.returncode}.")
    data = json.loads(proc.stdout, parse_float=Decimal)
    budget = data["subtype"] == "error_max_budget_usd"
    if (not structured and data["num_turns"] != 1) or (not budget and (data["is_error"] or data["subtype"] != "success")):
        raise RuntimeError(f"The request failed. Status {data['subtype']}.")
    if set(data["modelUsage"]) != {MODEL} or data["modelUsage"][MODEL]["provider"] != "firstParty":
        raise ValueError("Unexpected model or provider.")
    usage = data["usage"]
    extra = any(usage.get("server_tool_use", {}).values()) or len(usage["iterations"]) != 1
    if extra and not structured:
        raise ValueError("The client used tools or multiple requests.")
    if budget:
        reason = "budget"
    elif structured and (extra or data["num_turns"] > 2):
        reason = "tool"
    elif structured and data.get("structured_output") is not None:
        reason = "stop"
    else:
        reason = {"end_turn": "stop", "max_tokens": "length", "refusal": "refusal", "tool_use": "tool"}[data["stop_reason"]]
    row = dict(block=q.block, prompt=q.prompt, raw="" if budget else data["result"], reported_model=MODEL,
               stop=reason, at=datetime.now(UTC).isoformat(), ms=elapsed,
               input_tokens=sum(usage[k] for k in ("input_tokens", "cache_read_input_tokens",
                                                   "cache_creation_input_tokens")),
               cached=usage["cache_read_input_tokens"], written=usage["cache_creation_input_tokens"],
               output_tokens=usage["output_tokens"], thinking=usage["output_tokens_details"]["thinking_tokens"],
               usd=str(data["total_cost_usd"]))
    if structured:
        row.update(iterations=len(usage["iterations"]), client_turns=data["num_turns"],
                   structured=data.get("structured_output"), client_stop=data.get("stop_reason"))
    validate(row, model=MODELS["fable"])
    return row


def connect(name):
    if name == "fable":
        status = subprocess.check_output(["claude", "auth", "status", "--text"], text=True)
        if os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN") or "Claude Max account" not in status:
            raise SystemExit("Use the signed-in Claude Max client.")
        version = subprocess.check_output(["claude", "--version"], text=True).strip()
        options, ask = client(version), completion
    elif name == "carbon":
        exe = carbon.binary()
        if subprocess.run([exe, "login", "--status"], capture_output=True).returncode:
            raise SystemExit("Sign in with agy login before the Carbon run.")
        catalog = subprocess.check_output([exe, "models"], text=True)
        if carbon.FLAGS[1] not in catalog:
            raise SystemExit("The active Google account does not list Gemini 4 Carbon at low effort.")
        version = subprocess.check_output([exe, "--version"], text=True).strip()
        options, ask = carbon.client(version), carbon.completion
    else:
        status = subprocess.run(["codex", "login", "status"], capture_output=True, text=True)
        if status.returncode or "ChatGPT" not in status.stdout + status.stderr:
            raise SystemExit("Use the signed-in ChatGPT client.")
        version = subprocess.check_output(["codex", "--version"], text=True).strip()
        options, ask = astra.client(version), astra.completion
    return options, ask


def attach(log, *, ask, workers):
    path = log.path

    def fetch(log, pending):
        with path.open("a") as dst, ThreadPoolExecutor(workers) as pool:
            queue = iter(pending[workers:])
            jobs = {pool.submit(ask, q) for q in pending[:workers]}
            error = None
            while jobs:
                done, jobs = wait(jobs, return_when=FIRST_COMPLETED)
                for job in done:
                    if job.exception():
                        error = job.exception()
                        continue
                    row = job.result()
                    print(json.dumps(row), file=dst, flush=True)
                    log.rows[Query(row["block"], row["prompt"]).key] = row
                    if not error and (q := next(queue, None)):
                        jobs.add(pool.submit(ask, q))
                    if len(log.rows) % 10 == 1:
                        print(len(log.rows), "calls. List USD", sum(Decimal(r["usd"]) for r in log.rows.values()), flush=True)
            if error:
                raise error

    log.fetch = fetch


def collect(path, *, name, seeds, workers):
    options, ask = connect(name)
    path.parent.mkdir(exist_ok=True, parents=True)
    log = Log(path, name=name, client=options, create=True)
    attach(log, ask=ask, workers=workers)
    log.check_control()
    for wave in factory_queries():
        log(wave)
    for seed in seeds:
        pilot(seed, model=log.model, resolve=log)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=tuple(MODELS))
    parser.add_argument("log", type=Path)
    parser.add_argument("--workers", type=int, choices=range(1, 9), default=4)
    parser.add_argument("--seeds", type=int, choices=range(17), default=0)
    args = parser.parse_args()
    collect(args.log, name=args.name, seeds=SEEDS[:args.seeds], workers=args.workers)
