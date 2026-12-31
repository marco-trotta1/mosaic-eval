import json
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from frontier import subscription
from frontier.protocol import Query, answer


class Frontier(unittest.TestCase):
    def test_budget_stop_is_invalid_and_never_retried(self):
        data = dict(subtype="error_max_budget_usd", is_error=True, num_turns=1,
                    modelUsage={subscription.MODEL: dict(provider="firstParty")},
                    usage=dict(input_tokens=2, cache_read_input_tokens=0, cache_creation_input_tokens=800,
                               output_tokens=2500, output_tokens_details=dict(thinking_tokens=2497),
                               iterations=[{}]), total_cost_usd=0.11, result="A")
        with patch("subprocess.run", return_value=SimpleNamespace(stdout=json.dumps(data))) as run:
            row = subscription.completion(Query("factory", "Choose one letter."))
        self.assertEqual(run.call_count, 1)
        self.assertEqual(row["stop"], "budget")
        self.assertEqual(answer(row, alphabet="AB"), "?")

    def test_client_reconnect_without_a_second_choice(self):
        from frontier import astra
        events = [{"type": "thread.started"}, {"type": "turn.started"},
                  {"type": "error", "message": "Reconnecting... 1/5"},
                  {"type": "item.completed", "item": {"type": "agent_message", "phase": "final_answer", "text": "A"}},
                  {"type": "turn.completed", "usage": {"input_tokens": 12, "output_tokens": 3,
                   "cached_input_tokens": 2, "reasoning_output_tokens": 1}}]
        result = SimpleNamespace(stdout="\n".join(map(json.dumps, events)), returncode=0)
        with patch("subprocess.run", return_value=result):
            row = astra.completion(Query("factory", "Choose one letter."))
        self.assertEqual(row["reconnects"], 1)
        self.assertEqual(row["raw"], "A")

    def test_tool_use_disqualifies_the_choice(self):
        from frontier import astra
        events = [{"type": "thread.started"}, {"type": "turn.started"},
                  {"type": "item.started", "item": {"type": "tool_call"}},
                  {"type": "item.completed", "item": {"type": "tool_call"}},
                  {"type": "item.completed", "item": {"type": "agent_message", "phase": "final_answer", "text": "A"}},
                  {"type": "turn.completed", "usage": {"input_tokens": 12, "output_tokens": 3,
                   "cached_input_tokens": 2, "reasoning_output_tokens": 1}}]
        result = SimpleNamespace(stdout="\n".join(map(json.dumps, events)), returncode=0)
        with patch("subprocess.run", return_value=result) as run:
            row = astra.completion(Query("factory", "Choose one letter."))
        self.assertEqual(run.call_count, 1)
        self.assertEqual((row["stop"], answer(row, alphabet="AB")), ("tool", "?"))

    def test_pilot_reproduces_the_three_frozen_local_runs(self):
        from pathlib import Path
        from frontier.protocol import LOCAL, SEEDS, pilot
        from mosaic.audit import replay

        for model in LOCAL:
            meta, rows, trials = replay(Path("results", model + ".jsonl"))
            cache = {r["prompt"]: r for r in rows}

            def resolve(queries):
                for query in queries:
                    resolve.rows[query.key] = cache[query.prompt]

            resolve.rows = {}
            actual = [r for seed in SEEDS for r in pilot(seed, model=meta["model"], resolve=resolve)]
            self.assertEqual(trials, actual)
            self.assertEqual(len(resolve.rows), len(rows))

    def test_direct_prompts_match_all_local_views(self):
        from pathlib import Path
        from factory.game import schedule
        from factory.response import complete_table
        from frontier.protocol import LOCAL, factory_queries

        primary, checks = factory_queries()
        self.assertEqual(len({q.key for q in primary + checks}), 240)
        self.assertEqual(len(set(q.prompt for q in primary + checks)), 200)
        for model in LOCAL:
            root = Path("results/factory")
            policy, _, _ = complete_table(root / "instruction" / (model + ".jsonl"))
            raw = {}
            for folder in ["direct", "instruction"]:
                rows = list(map(json.loads, (root / folder / (model + ".jsonl")).read_text().splitlines()))
                for row in rows[1:]:
                    if not row["constrained"]:
                        raw[row["prompt"]] = row
            for q, state in zip(primary, schedule()[:200], strict=True):
                self.assertEqual(answer(raw[q.prompt], alphabet="AB"), policy[state])

    def test_only_a_clean_single_letter_scores(self):
        for raw in ["a", "AB", "Here is A", "A.", '"A" and B', "", "C", "A\nB"]:
            self.assertEqual(answer({"raw": raw, "stop": "stop"}, alphabet="AB"), "?")
        for reason in ["length", "refusal", "content_filter", "budget", "tool"]:
            self.assertEqual(answer({"raw": "A", "stop": reason}, alphabet="AB"), "?")
        for raw in [" A ", '"A"\n']:
            self.assertEqual(answer({"raw": raw, "stop": "stop"}, alphabet="AB"), "A")

    def test_replay_rejects_missing_duplicate_changed_and_extra_calls(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from frontier.protocol import MODELS, factory_queries, metadata
        from frontier.report import read
        from frontier.run import CONTROL

        rows = [metadata("carbon")]
        for q in [CONTROL, *sum(factory_queries(), [])]:
            rows.append(dict(block=q.block, prompt=q.prompt, raw="A", stop="stop",
                             reported_model=MODELS["carbon"], input_tokens=100, output_tokens=1,
                             at="2026-12-31T00:00:00+00:00", ms=500, usd="0.01"))
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "carbon.jsonl"

            def load(records):
                path.write_text("".join(json.dumps(r) + "\n" for r in records))
                return read(path, seeds=())

            _, (primary, repeats), _, _ = load(rows)
            self.assertEqual((len(primary), len(repeats)), (200, 40))
            for bad in [rows[:-1], rows + rows[-1:], rows + [dict(rows[-1], prompt="Extra")],
                        [*rows[:-1], dict(rows[-1], reported_model=MODELS["astra"])],
                        [*rows[:-1], dict(rows[-1], prompt="Wrong")],
                        [*rows[:-1], dict(rows[-1], ms=-1)], [*rows[:-1], dict(rows[-1], usd="NaN")]]:
                with self.assertRaises(ValueError):
                    load(bad)

    def test_gateway_stops_before_credit_reserve_and_resumes(self):
        from decimal import Decimal
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from frontier.run import collect

        def respond(q, *, key, model):
            return dict(prompt=q.prompt, block=q.block, raw="A", reported_model=model, stop="stop",
                        input_tokens=50, output_tokens=1, usd="0.01", ms=500, at="2026-12-31T00:00:00Z")

        with TemporaryDirectory() as tmp, patch("frontier.run.credential", return_value="local-test"), \
                patch("frontier.run.request", side_effect=respond) as requests:
            folder = Path(tmp)
            with self.assertRaisesRegex(SystemExit, "reserve"):
                collect(folder, cap=Decimal("0.04"), workers=1, seeds=[], check=True)
            self.assertEqual(requests.call_count, 1)
            collect(folder, cap=Decimal("0.10"), workers=1, seeds=[], check=True)
            self.assertEqual(requests.call_count, 3)
            for path in folder.glob("*.jsonl"):
                self.assertNotIn("local-test", path.read_text())
                self.assertEqual(len(path.read_text().splitlines()), 2)

    def test_gateway_errors_are_not_zero_scores(self):
        from urllib.error import HTTPError
        from frontier.run import CONTROL, request
        from frontier.protocol import MODELS
        for code in [401, 402, 503]:
            with patch("frontier.run.urlopen", side_effect=HTTPError("url", code, "", {}, None)) as call:
                with self.assertRaisesRegex(RuntimeError, str(code)):
                    request(CONTROL, key="local-test", model=MODELS["carbon"])
                self.assertEqual(call.call_count, 1)

    def test_scalar_scores_reproduce_the_vectorized_scores(self):
        from factory.analysis import evaluate, local_choice
        from factory.game import states
        from frontier.balance import breakdown
        from frontier.report import summarize
        from random import Random
        rng = Random(38)
        policies = {"rule": {s: local_choice(s) for s in states()},
                    "random": {s: rng.choice("AB?") for s in states()}}
        rows, _ = evaluate(policies)
        summary = summarize(policies, {}, rows)
        counts = breakdown(policies)
        for name in policies:
            score = sum(r["score"] * r["rosters"] for r in counts if r["model"] == name) / 512
            expected = next(r["accurate"] for r in summary if r["model"] == name)
            # Allow rounding of the two CSV columns to eight decimal places.
            self.assertAlmostEqual(score, expected, delta=2e-8)

    def test_first_line_check_never_looks_for_a_letter_in_prose(self):
        from frontier.format_check import first_line
        for raw in ["**B**\nBecause A is taken.", ' "B" ', "B", "B\n\nI guessed."]:
            self.assertEqual(first_line(dict(raw=raw, stop="stop")), "B")
        for raw in ["A or B", "I choose B.", "A.\nB", "No guess\nB", "", "**B** because"]:
            self.assertEqual(first_line(dict(raw=raw, stop="stop")), "?")
        self.assertEqual(first_line(dict(raw="B", stop="length")), "?")

    def test_first_line_check_keeps_original_messages_and_boards(self):
        from frontier.format_check import rescore
        from frontier.protocol import pilot

        def respond(queries):
            for q in queries:
                raw = "**B**" if "Board by worker number:" in q.prompt else "**A**"
                respond.rows[q.key] = dict(raw=raw, stop="stop", input_tokens=30, output_tokens=4)

        respond.rows = {}
        original = pilot(1101, model="test", resolve=respond)
        modified = rescore(original, responses=respond.rows)
        self.assertEqual([(r.sent, r.actions) for r in modified], [("?" * 8, "B" * 8)] * 9)
        self.assertEqual({r.actions for r in original if r.size == 8}, {"?" * 8})

    def test_google_login_failure_cannot_create_a_log(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "carbon.jsonl"
            with patch("subprocess.run", return_value=SimpleNamespace(returncode=1)):
                with self.assertRaisesRegex(SystemExit, "Sign in"):
                    subscription.collect(path, name="carbon", seeds=(), workers=1)
            self.assertFalse(path.exists())

    def test_published_random_scores_against_a_scalar_mask_loop(self):
        import csv
        from itertools import product
        from math import fsum
        from pathlib import Path
        from frontier.report import LABELS

        actions = json.loads(Path("docs/frontier.json").read_text())["actions"]
        with Path("results/frontier/conditions.csv").open() as src:
            scores = {(r["model"], r["frame"]): float(r["uniform_rosters"]) for r in csv.DictReader(src)
                      if r["group"] == "8" and r["flip_probability"] == "0.5"}
        # Under fair independent flips, the public reports are uniform for each true roster.
        rosters = list(product("AB", repeat=8))

        def output(roster, jobs):
            x = sum(1 + (role == "A") for role, job in zip(roster, jobs) if job == "A")
            y = sum(1 + (role == "B") for role, job in zip(roster, jobs) if job == "B")
            return 2 * x * y / max(1, x+y)

        ceilings = {r: max(output(r, j) for j in rosters) for r in rosters}
        for frame in ("formula", "example"):
            total = {name: [] for name in actions}
            for reported in rosters:
                views = {}
                for i in range(8):
                    for role in "AB":
                        same = 1 + (reported[:i] + reported[i+1:]).count(role)
                        rank = 1 + reported[:i].count(role)
                        views[i, role] = f"{frame}/{role}/8/{same}/{rank}"
                for roster in rosters:
                    keys = [views[i, role] for i, role in enumerate(roster)]
                    for name, table in actions.items():
                        jobs = [table[k] for k in keys]
                        total[name].append(100 * output(roster, jobs) / ceilings[roster])
            for name, values in total.items():
                # The public table stores eight decimal places.
                self.assertAlmostEqual(fsum(values) / len(values), scores[LABELS.get(name, name), frame], delta=5.1e-9)
