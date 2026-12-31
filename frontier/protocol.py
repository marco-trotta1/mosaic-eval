"""Generate each round from the exact prompts and replies of the preceding round."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from math import isfinite
import platform
import re

from factory.game import schedule
from factory.probe import N, SUFFIX
from factory.run import version
from mosaic.audit import score
from mosaic.run import digest, source_id
from mosaic.tasks import (
    LETTERS, SEEDS, SIZES, Channel, Task, act_prompt, generate, guidance, send_prompt, view,
)

MODELS = {
    "astra": "openai/gpt-6.3-astra",
    "fable": "anthropic/claude-fable-5.2",
    "carbon": "google/gemini-4-carbon",
}
LOCAL = ("llama", "gemma", "qwen")
OPTIONS = {"reasoning_effort": "low", "max_completion_tokens": 512}
ENDPOINT = "https://ai-gateway.vercel.sh/v1/chat/completions"


@dataclass(frozen=True)
class Query:
    block: str
    prompt: str

    @property
    def key(self):
        # Only the reliability check repeats a physical request.
        return ("repeat-" if self.block == "repeat" else "") + digest(self.prompt)

    @property
    def alphabet(self):
        return LETTERS if self.block.startswith("seed-") else "AB"


def metadata(name):
    return dict(model=MODELS[name], endpoint=ENDPOINT, options=OPTIONS, python=platform.python_version(),
                mosaic=source_id(), factory=version(), suffix=SUFFIX, seeds=list(SEEDS), protocol=1)


def answer(row, *, alphabet):
    if row["stop"] != "stop":
        return "?"
    value = row["raw"].strip()
    for letter in alphabet:
        if value in (letter, f'"{letter}"'):
            return letter
    return "?"


def validate(row, *, model):
    provider, slug = model.split("/")
    reported = row["reported_model"].removeprefix(provider + "/")
    expected = slug.replace(".", "-")
    if not re.fullmatch(re.escape(expected) + r"(?:-\d{4}-?\d{2}-?\d{2})?", reported.replace(".", "-")):
        raise ValueError("The response names a different model.")
    if not isinstance(row["raw"], str) or row["stop"] not in ("stop", "length", "content_filter", "refusal", "budget", "tool"):
        raise ValueError("Invalid completion.")
    if not (type(row["input_tokens"]) is int and row["input_tokens"] > 0
            and type(row["output_tokens"]) is int and row["output_tokens"] >= 0
            and isfinite(row["ms"]) and row["ms"] > 0 and datetime.fromisoformat(row["at"]).tzinfo):
        raise ValueError("Invalid usage or timing.")
    cost = Decimal(row["usd"])
    if not cost.is_finite() or cost < 0:
        raise ValueError("Invalid inference cost.")


def factory_queries():
    ordered = schedule()
    return [Query("factory", s.prompt() + SUFFIX) for s in ordered[:-N]], [
        Query("repeat", s.prompt() + SUFFIX) for s in ordered[-N:]]


def pilot(seed, *, model, resolve, parse=answer):
    """Resolve two independent waves. Reuse identical prompts across conditions."""
    worlds = [generate(task=task, seed=seed) for task in Task]
    block = f"seed-{seed}"
    first = {w: [Query(block, send_prompt(w, worker=i)) for i in range(max(SIZES))] for w in worlds}
    resolve([q for group in first.values() for q in group])
    plan = []
    for world in worlds:
        for size in SIZES:
            messages = [resolve.rows[q.key] for q in first[world][:size]]
            sent = "".join(parse(row, alphabet=LETTERS) for row in messages)
            guide = guidance(world, size=size)
            for channel in Channel:
                decisions = []
                for i in range(size):
                    board = view(channel=channel, worker=i, sent=sent, guide=guide)
                    decisions.append(Query(block, act_prompt(world, worker=i, board=board)))
                plan.append((world, messages, sent, channel, decisions))
    resolve([q for *_, group in plan for q in group])
    trials = []
    for world, messages, sent, channel, decisions in plan:
        replies = [resolve.rows[q.key] for q in decisions]
        actions = "".join(parse(row, alphabet=LETTERS) for row in replies)
        tokens = sum(r["input_tokens"] + r["output_tokens"] for r in messages + replies)
        trials.append(score(world, model=model, channel=channel, sent=sent, actions=actions, tokens=tokens))
    return trials
