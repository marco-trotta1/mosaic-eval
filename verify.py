"""Regenerate the public tables from raw replies. No model or network is used."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from controlled.report import build as controlled
from exchange.report import build as exchange
from figures.build import build as charts
from factory.report import build
from frontier.report import build as hosted
from factory.response import build as sensitivity
from factory.probe import report as probe
from mosaic.report import report
from mosaic.tasks import SEEDS
from mosaic.replicate import report as confirmation

RESULTS = Path("results")
MODELS = ["llama.jsonl", "gemma.jsonl", "qwen.jsonl"]


def verify(*, figures: bool):
    pilot = [RESULTS / name for name in MODELS]
    factory = [RESULTS / "factory" / name for name in MODELS]
    for a, b in zip(pilot, factory, strict=True):
        with a.open() as first, b.open() as second:
            left, right = json.loads(next(first)), json.loads(next(second))
        for key in ("model", "weights", "ollama", "options", "quantization", "think_false"):
            if left[key] != right[key]:
                raise ValueError(f"{a} and {b} differ on {key}.")
    with TemporaryDirectory() as tmp:
        dst = Path(tmp)
        report(logs=pilot, out=dst)
        build(logs=factory, out=dst / "factory", web=dst / "replay.json")
        for folder in ("probe", "direct"):
            probe(logs=[RESULTS / "factory" / folder / name for name in MODELS], out=dst / "factory" / folder)
        sensitivity(logs=[RESULTS / "factory/instruction" / name for name in MODELS],
                    out=dst / "factory/instruction", web=dst / "direct.json")
        confirmation(RESULTS / "confirmation/gemma.jsonl", out=dst / "confirmation")
        hosted(logs=[RESULTS / "frontier" / name for name in ("astra.jsonl", "fable.jsonl")],
               out=dst / "frontier", web=dst / "frontier.json", seeds=SEEDS[:4])
        controlled(RESULTS / "controlled", out=dst / "controlled")
        exchange(RESULTS / "exchange", out=dst / "exchange")
        charts(dst, out=dst / "figures")
        for output in sorted(dst.rglob("*")):
            if output.is_dir() or (output.suffix == ".png" and not figures):
                continue
            saved = RESULTS / output.relative_to(dst)
            if output.name in {"replay.json", "direct.json", "frontier.json"}:
                saved = Path("docs") / output.name
            if saved.read_bytes() != output.read_bytes():
                raise ValueError(f"The regenerated file differs from {saved}.")
            print("Matched", saved)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figures", action="store_true", help="Also require identical PNG bytes.")
    verify(figures=parser.parse_args().figures)
