"""Collect independent, resumable requests via Vercel AI Gateway."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import UTC, datetime
from decimal import Decimal
import json
import os
from pathlib import Path
from time import perf_counter, sleep
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from .protocol import ENDPOINT, MODELS, OPTIONS, SEEDS, Query, answer, factory_queries, metadata, pilot, validate

CONTROL = Query("control", "Return only the letter A.")
# At the listed rates, allow 1,440 input tokens and 512 output tokens at USD 8/40 per million.
RESERVE = Decimal("0.032")


def credential():
    key = os.environ.get("AI_GATEWAY_API_KEY", "")
    path = Path(".env.local")
    if not key and path.is_file():
        for line in path.read_text().splitlines():
            if line.startswith("AI_GATEWAY_API_KEY="):
                key = line.split("=", 1)[1].strip().strip("\"'")
    if not key or not key.isprintable() or " " in key:
        raise SystemExit("Set AI_GATEWAY_API_KEY in the environment or in .env.local.")
    return key


def request(query, *, key, model):
    body = dict(model=model, messages=[dict(role="user", content=query.prompt)], **OPTIONS)
    req = Request(ENDPOINT, json.dumps(body).encode(),
                  {"Content-Type": "application/json", "Authorization": "Bearer " + key})
    start = perf_counter()
    for attempt in range(4):
        try:
            with urlopen(req, timeout=120) as response:
                data = json.load(response, parse_float=Decimal)
            break
        except HTTPError as exc:
            if exc.code != 429 or attempt == 3:
                raise RuntimeError(f"{model} returned HTTP {exc.code}. Check access, credit and settings.") from None
            delay = exc.headers.get("Retry-After", "")
            sleep(min(120, int(delay)) if delay.isdigit() else 5 * 2**attempt)
    choice, = data["choices"]
    usage = data["usage"]
    raw = choice["message"].get("content")
    row = dict(block=query.block, prompt=query.prompt, raw="" if raw is None else raw,
               reported_model=data["model"], stop=choice["finish_reason"],
               input_tokens=usage["prompt_tokens"], output_tokens=usage["completion_tokens"],
               usd=str(usage["cost"]), at=datetime.now(UTC).isoformat(), retries=attempt,
               ms=round((perf_counter() - start) * 1000, 3))
    validate(row, model=model)
    return row


class Log:
    """Only the collector can supply missing rows. Offline replay requires every row."""

    def __init__(self, path, *, name, create=False, client=None):
        self.path = path
        self.rows = {}
        self.used = set()
        self.fetch = None
        meta = metadata(name) if name in MODELS else {}
        if client is not None:
            meta.update(client)
        self.model = meta["model"]
        if create and not path.exists():
            with path.open("x") as dst:
                print(json.dumps(meta), file=dst)
        with path.open() as src:
            recorded = json.loads(next(src))
            if not create:
                meta["python"] = recorded["python"]
            if recorded != meta:
                raise ValueError("The model, prompts or settings changed.")
            for line in src:
                row = json.loads(line)
                validate(row, model=self.model)
                key = Query(row["block"], row["prompt"]).key
                if key in self.rows:
                    raise ValueError("Duplicate request.")
                self.rows[key] = row

    def __call__(self, queries):
        pending = {}
        for q in queries:
            if q.key not in self.used:
                self.used.add(q.key)
                if q.key not in self.rows:
                    pending[q.key] = q
                elif self.rows[q.key]["block"] != q.block:
                    raise ValueError("Unexpected request block.")
        if pending:
            if self.fetch is None:
                raise ValueError(f"Missing {len(pending)} requests for {self.model}.")
            self.fetch(self, list(pending.values()))

    def check_control(self):
        self([CONTROL])
        if answer(self.rows[CONTROL.key], alphabet="AB") != "A":
            raise ValueError(f"{self.model} failed the unscored format control. Inspect the log.")


def collect(folder, *, cap, workers, seeds, check):
    key = credential()
    folder.mkdir(exist_ok=True, parents=True)
    logs = [Log(folder / f"{name}.jsonl", name=name, create=True) for name in MODELS]
    spent = sum((Decimal(r["usd"]) for log in logs for r in log.rows.values()), Decimal(0))

    def fetch(log, pending):
        nonlocal spent
        with log.path.open("a") as dst, ThreadPoolExecutor(workers) as pool:
            while pending:
                n = min(workers, len(pending), int((cap - spent) // RESERVE))
                if n < 1:
                    raise SystemExit(f"Stop at the spending reserve. Recorded cost USD {spent}.")
                jobs = [pool.submit(request, q, key=key, model=log.model) for q in pending[:n]]
                errors = []
                for job in as_completed(jobs):
                    if job.exception():
                        errors.append(job.exception())
                        continue
                    row = job.result()
                    print(json.dumps(row), file=dst, flush=True)
                    spent += Decimal(row["usd"])
                    log.rows[Query(row["block"], row["prompt"]).key] = row
                if errors:
                    raise errors[0]
                del pending[:n]
                print(log.model, len(log.rows), "saved. Total USD", spent, flush=True)

    for log in logs:
        log.fetch = fetch
        log.check_control()
    if check:
        return
    for wave in factory_queries():
        for log in logs:
            log(wave)
    for seed in seeds:
        for log in logs:
            pilot(seed, model=log.model, resolve=log)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--max-usd", type=Decimal, required=True, help="Include all saved calls in this folder.")
    parser.add_argument("--workers", type=int, choices=range(1, 17), default=6)
    parser.add_argument("--seeds", type=int, choices=range(17), default=16, help="First N pilot seeds after Factory.")
    parser.add_argument("--check", action="store_true", help="Only run the three one-letter controls.")
    args = parser.parse_args()
    if not args.max_usd.is_finite() or args.max_usd <= 0:
        parser.error("Set a positive, finite USD limit.")
    collect(args.folder, cap=args.max_usd, workers=args.workers, seeds=SEEDS[:args.seeds], check=args.check)
