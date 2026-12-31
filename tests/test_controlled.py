from subprocess import TimeoutExpired
import unittest
from unittest.mock import Mock

from controlled import run


class Controlled(unittest.TestCase):
    def test_timeout_without_answer_can_resume_once(self):
        client = Mock(side_effect=[TimeoutExpired(["model"], 180), {"ms": 1, "raw": "A"}])
        row = run.request(run.CONTROLS[0], ask=client)
        self.assertEqual(row["timeouts"], 1)
        self.assertEqual(client.call_count, 2)
        client = Mock(side_effect=TimeoutExpired(["model"], 180, output=b'{"phase":"final_answer"}'))
        with self.assertRaises(TimeoutExpired):
            run.request(run.CONTROLS[0], ask=client)
        self.assertEqual(client.call_count, 1)

    def test_one_field_contract(self):
        import json

        for letter in run.LETTERS:
            r = dict(raw=json.dumps({"answer": letter}), stop="stop", thinking=256, output_tokens=270)
            self.assertEqual(run.decode(r, budget=256), letter)
            self.assertEqual(run.decode(r, budget=255), "?")
            self.assertEqual(run.decode(r, budget=None), letter)
            self.assertEqual(run.decode({**r, "stop": "length"}, budget=256), "?")
            self.assertEqual(run.decode({**r, "structured": {"answer": "Z"}}, budget=256), "?")
            for value in (-1, 271, None, True, 12.2):
                with self.assertRaises(ValueError):
                    run.decode({**r, "thinking": value}, budget=None)
        for raw in ('A', '"A"', 'answer A', '{"answer":"a"}', '{"answer":"AA"}', '{"answer":"A","x":1}',
                    '{"answer":"A","answer":"H"}', '{"answer":"H"} then H', '[["answer","A"]]', '{}'):
            self.assertEqual(run.decode({**r, "raw": raw}, budget=None), "?")

    def test_changing_the_cap_regenerates_the_board_before_scoring(self):
        from frontier.protocol import pilot
        from functools import partial
        from mosaic.tasks import Channel, Task

        class Responses:
            def __init__(self):
                self.rows = {}

            def __call__(self, queries):
                for q in queries:
                    send = "Send the code" in q.prompt
                    hides = "Board by worker number: 1=? 2=H" in q.prompt
                    row = dict(raw='{"answer":"B"}' if hides else '{"answer":"H"}', stop="stop",
                               thinking=257 if send and "worker 1." in q.prompt else 0,
                               input_tokens=100, output_tokens=300)
                    self.rows.setdefault(q.key, row)

        log = Responses()

        def score(budget):
            return {(t.size, t.channel): t for t in pilot(1101, model="test", resolve=log,
                    parse=partial(run.decode, budget=budget)) if t.task == Task.RELAY}

        allowed = score(257)
        before = len(log.rows)
        limited = score(256)
        self.assertGreater(len(log.rows), before)
        self.assertEqual(limited[8, Channel.LIVE].sent, "?HHHHHHH")
        self.assertEqual(limited[8, Channel.LIVE].actions, "BBBBBBBB")
        self.assertEqual(allowed[8, Channel.LIVE].actions, "HHHHHHHH")
        self.assertEqual(limited[8, Channel.GUIDED].actions, allowed[8, Channel.GUIDED].actions)
        self.assertEqual(score(257), allowed)

    def test_exact_sign_test_includes_ties_and_corrects_the_family(self):
        from dataclasses import replace
        from controlled.analysis import paired, vector
        from mosaic.tasks import Channel, SEEDS, Task, generate
        from mosaic.audit import independent

        neutral = [replace(independent(generate(seed=s, task=t), size=8), channel=c, units=0)
                   for s in SEEDS for t in Task for c in Channel]
        better = [replace(t, units=8 if t.channel == Channel.LIVE else 0) for t in neutral]
        pairs = paired({"high": better, "low": neutral, "equal": neutral})
        self.assertAlmostEqual(pairs[0]["gap_pp"], 100)
        self.assertAlmostEqual(pairs[0]["p_exact"], 2/65536)
        self.assertAlmostEqual(pairs[1]["p_holm"], 6/65536)
        self.assertEqual(pairs[2]["ties"], 16)
        self.assertAlmostEqual(pairs[2]["p_holm"], 1)
        with self.assertRaises(ValueError):
            vector(better[:-1])
        with self.assertRaises(ValueError):
            vector(better + better[:1])

    def test_missing_extra_and_duplicate_requests_fail_replay(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from controlled.analysis import read

        source = Path("results/controlled/llama.jsonl")
        rows = source.read_text().splitlines(keepends=True)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / source.name
            for corrupt in (rows[:-1], rows + rows[-1:], rows + [rows[-1].replace('You are worker', 'Extra worker')]):
                path.write_text("".join(corrupt))
                with self.assertRaises(ValueError):
                    read(path)

    def test_published_units_from_the_game_rules_at_every_cutoff(self):
        import csv
        from collections import Counter
        from pathlib import Path
        from controlled.analysis import NAMES
        from mosaic.tasks import LETTERS, SEEDS, SIZES, Channel, Task, generate

        worlds = {(s, t): generate(seed=s, task=t) for s in SEEDS for t in Task}
        seen = set()
        with Path("results/controlled/budget-trials.csv").open() as src:
            for row in csv.DictReader(src):
                seed, task, size = int(row["seed"]), Task(row["task"]), int(row["size"])
                key = (row["model"], row["budget"], seed, task, size, Channel(row["channel"]))
                self.assertNotIn(key, seen)
                seen.add(key)
                w, actions = worlds[seed, task], row["actions"]
                self.assertEqual(len(actions), size)
                cards = w.cards[:size]
                if task == Task.RELAY:
                    expected = sum(a == w.keys[i][cards[i-1].index("8")] for i, a in enumerate(actions))
                elif task == Task.MEET:
                    valid = [x for i, x in enumerate(LETTERS) if all(card[i] != "1" for card in cards)]
                    target = min(valid, key=w.order.index)
                    expected = size if actions == target*size else 0
                else:
                    bookings = Counter(a for a, card in zip(actions, cards, strict=True) if a in card)
                    expected = sum(n == 1 for n in bookings.values())
                self.assertEqual(int(row["units"]), expected, key)
        self.assertEqual(len(seen), len(NAMES)*len(run.BUDGETS)*len(SEEDS)*len(Task)*len(SIZES)*len(Channel))
