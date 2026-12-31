"""Use the OpenAI client as a single-turn text model in an empty temporary folder."""

from datetime import UTC, datetime
from decimal import Decimal
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter

from .protocol import MODELS, validate

MODEL = "gpt-6.3-astra"
SYSTEM = "Follow the user's instructions. Answer directly without using tools."
FLAGS = ["exec", "-m", MODEL, "--effort", "low", "--no-subagents", "--no-read-memories",
         "--ignore-user-config", "--ephemeral", "--sandbox", "read-only", "--skip-git-repo-check",
         "--web-search", "disabled", "--disable", "apps", "--disable", "plugins", "--disable", "shell_tool",
         "--disable", "unified_exec", "--disable", "multi_agent", "--disable", "multi_agent_v2",
         "--enable", "skip_host_skill_discovery", "-c", "project_doc_max_bytes=0", "--json"]


def client(version):
    return dict(endpoint="Codex via ChatGPT", options=FLAGS, system=SYSTEM,
                client_version=version, cost_basis="estimated list")


def completion(q, *, system=SYSTEM, schema=None):
    with TemporaryDirectory() as tmp:
        instructions = Path(tmp) / "instructions.txt"
        instructions.write_text(system + "\n")
        extra = []
        if schema is not None:
            contract = Path(tmp) / "answer.json"
            contract.write_text(json.dumps(schema))
            extra = ["--output-schema", str(contract)]
        start = perf_counter()
        proc = subprocess.run(["codex", *FLAGS, *extra, "-c", f"model_instructions_file='{instructions}'", q.prompt],
                              cwd=tmp, capture_output=True, stdin=subprocess.DEVNULL, timeout=180)
        elapsed = round((perf_counter() - start) * 1000, 3)
    events = [json.loads(line) for line in proc.stdout.splitlines()]
    if proc.returncode or not events or events[-1]["type"] != "turn.completed":
        if events:
            print(str(events[-1].get("error", ""))[:170])
        raise RuntimeError("The OpenAI client did not complete the request. Check access and quota.")
    replies = []
    reconnects = 0
    tool = False
    for event in events:
        if event["type"] in ("thread.started", "turn.started", "turn.completed"):
            continue
        if event["type"] == "error" and event.get("message", "").startswith("Reconnecting"):
            reconnects += 1
            continue
        item = event.get("item", {})
        if item.get("type") in {"tool_call", "command_execution", "mcp_tool_call", "web_search", "file_change"}:
            tool = True
            continue
        if item.get("type") == "error" and "Under-development features enabled:" in item["message"]:
            continue
        if item.get("type") == "agent_message" and item.get("phase") == "commentary":
            tool = True
            continue
        if event["type"] == "item.completed" and item.get("phase") == "final_answer":
            replies.append(item["text"])
        else:
            print(str(event.get("message", ""))[:140])
            raise ValueError(f"Unexpected OpenAI event {event['type']} with item {item.get('type')}.")
    raw, = replies
    usage = events[-1]["usage"]
    cached = usage["cached_input_tokens"]
    total, output = usage["input_tokens"], usage["output_tokens"]
    if usage.get("cache_write_input_tokens", 0):
        raise ValueError("Check the rates for cache writes.")
    cost = (8 * (total - cached) + Decimal("0.4") * cached + 40 * output) / 1_000_000
    row = dict(block=q.block, prompt=q.prompt, raw=raw, reported_model=MODEL, model_source="requested",
               stop="tool" if tool else "stop", reconnects=reconnects, at=datetime.now(UTC).isoformat(), ms=elapsed,
               input_tokens=total, cached=cached, written=0, output_tokens=output,
               thinking=usage["reasoning_output_tokens"], usd=str(cost))
    validate(row, model=MODELS["astra"])
    return row
