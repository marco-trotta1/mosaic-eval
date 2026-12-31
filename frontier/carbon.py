"""Collect a single Carbon response through the signed-in Google client."""

from datetime import UTC, datetime
from decimal import Decimal
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter

from .protocol import MODELS, validate

MODEL = "gemini-4-carbon"
FLAGS = ["--model", MODEL + "-low", "--no-server", "--sandbox", "--mode", "plan",
         "--disable-slash-commands", "--output-format", "json", "--print-timeout", "2m"]


def binary():
    return str(Path(os.environ["AGY_BIN"]).resolve()) if "AGY_BIN" in os.environ else "agy"


def client(version):
    return dict(endpoint="Google Antigravity", options=FLAGS, client_version=version, cost_basis="estimated list")


def completion(q):
    with TemporaryDirectory() as tmp:
        start = perf_counter()
        proc = subprocess.run([binary(), *FLAGS, "-p", q.prompt], cwd=tmp, capture_output=True,
                              stdin=subprocess.DEVNULL, timeout=150)
        elapsed = round((perf_counter() - start) * 1000, 3)
    if proc.returncode:
        raise RuntimeError("The Google client failed. Check sign-in and model access.")
    data = json.loads(proc.stdout)
    if data["status"] != "SUCCESS" or data.get("error"):
        raise RuntimeError("The Google client did not complete the request.")
    usage = data["usage"]
    total, output, cached = usage["input_tokens"], usage["output_tokens"], usage["cache_read_tokens"]
    if total + output != usage["total_tokens"] or not 0 <= cached <= total:
        raise ValueError("Inconsistent Google token counts.")
    cost = (4 * (total - cached) + Decimal("0.2") * cached + 20 * output) / 1_000_000
    row = dict(block=q.block, prompt=q.prompt, raw=data["response"], reported_model=MODEL,
               model_source="requested", stop="stop" if data["num_turns"] == 1 else "tool",
               at=datetime.now(UTC).isoformat(), ms=elapsed, input_tokens=total, cached=cached,
               written=0, output_tokens=output, thinking=usage["thinking_tokens"], usd=str(cost))
    validate(row, model=MODELS["carbon"])
    return row
