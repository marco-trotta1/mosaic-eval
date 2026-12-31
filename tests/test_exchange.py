import unittest
from itertools import product
from pathlib import Path
from dataclasses import replace
import json
from exchange.world import Task, Ledger, generate, plans, best, payout, suite, greedy
from exchange.protocol import Arm, parse, schedule


class WorldTests(unittest.TestCase):
    def test_exploratory_relay(self):
        record = json.loads(Path("results/exchange/relay-demo.json").read_text())
        w = generate(Task.GRID, seed=record["seed"])
        self.assertEqual([c.text() for c in w.ledgers[:3]], record["ledger"])
        self.assertEqual(sum(payout(w, "ABA")), 17)
        new = Ledger(7, 5, 11, 2)
        self.assertEqual(new.text(), record["correction"]["ledger"])
        updated = replace(w, ledgers=(*w.ledgers[:2], new, w.ledgers[3]))
        self.assertEqual(best(updated, size=3), record["best_after"])
        self.assertEqual(sum(payout(updated, record["best_after"])), record["best_earnings"])
        self.assertEqual(list(payout(updated, "".join(record["actions"]))), record["earned"])

    def test_independent_scores(self):
        for w in suite("dev"):
            for n in (1, 2, 4):
                for p in map("".join, product("AB?", repeat=n)):
                    for i, choice in enumerate(p):
                        points = 0 if choice == "?" else w.ledgers[i].values["AB".index(choice)]
                        if n > 1 and points:
                            if w.task == Task.FREIGHT:
                                dock = w.docks[i]["AB".index(choice)]
                                if any(
                                    j != i and c != "?" and w.docks[j]["AB".index(c)] == dock
                                    for j, c in enumerate(p)
                                ):
                                    points = 0
                            elif w.task == Task.GRID and i:
                                need = choice if w.links[i] == "S" else ("B" if choice == "A" else "A")
                                if p[i - 1] != need:
                                    points = 0
                            elif (
                                w.task == Task.BATCH
                                and choice == "B"
                                and p.count("B") >= min(n, w.quota + 1)
                            ):
                                points = 0
                        self.assertEqual(payout(w, p)[i], points, (w.key, p, i))

    def test_no_private_optimum(self):
        for w in suite("test"):
            scores = [sum(payout(w, p)) for p in plans(4)]
            self.assertEqual(scores.count(max(scores)), 1)
            self.assertGreaterEqual(max(scores) - sum(payout(w, greedy(w, size=4))), 3)

    def test_selection_uses_no_model_responses(self):
        seen = set()
        for w in suite("test"):
            before = w.before()
            self.assertEqual(sum(x != y for x, y in zip(w.ledgers, before.ledgers, strict=True)), 1)
            old, new = (best(v, size=4) for v in (before, w))
            self.assertNotEqual(old[w.changed], new[w.changed])
            self.assertGreaterEqual(sum(a != b for a, b in zip(old, new, strict=True)), 2)
            self.assertGreaterEqual(sum(payout(w, new)) - sum(payout(w, old)), 3)
            self.assertEqual(sum(sum(payout(before, p)) == sum(payout(before, old)) for p in plans(4)), 1)
            seen.add((w.task, w.ledgers, before.ledgers))
        self.assertEqual(len(seen), 108)
        self.assertTrue({w.key for w in suite("dev")}.isdisjoint(w.key for w in suite("test")))

    def test_only_publicly_recoverable_payloads_pass(self):
        malformed = [
            '{"a":1,"a":2,"b":3}',
            '{"a":true,"b":3}',
            '{"a":3,"b":7.0}',
            '{"a":0,"b":8}',
            '{"a":2,"b":1,"x":0}',
            "A",
            '{"a":"8","b":4}',
            '{"a":3,"b":4} later',
        ]
        for raw in malformed:
            self.assertEqual(parse(raw, stage="report", size=0, stop="stop"), "??")
        for p in plans(4):
            text = json.dumps({"plan": p, "b": 7, "a": 4})
            self.assertEqual(parse(text, stage="plan", size=4, stop="stop"), "47" + p)
            self.assertEqual(parse(text, stage="plan", size=4, stop="length"), "??????")

    def test_recipient_histories_and_call_counts(self):
        w = suite("dev")[0]
        turns = {}

        def batch(requests):
            replies = []
            for q in requests:
                self.assertNotIn(q.key, turns)
                turns[q.key] = q.prompt
                replies.append(
                    "12" if q.stage == "report" else "34" + "A" * q.size if q.stage == "plan" else "B"
                )
            return tuple(replies)

        tree = schedule(w, batch)
        self.assertEqual(len(turns), 53)
        self.assertEqual(len(tree), 11)
        for i in range(4):
            for arm in Arm:
                text = turns[f"{w.key}/4/act/{arm}/{i + 1}"]
                self.assertIn((w.before() if arm == Arm.STABLE else w).ledgers[i].text(), text)
                if arm == Arm.GUIDE:
                    self.assertEqual(text.count("plan=" + best(w, size=4)), 4)
                    continue
                for j in range(4):
                    v = j == i or arm not in (Arm.PRIVATE, Arm.STALE)
                    old = j == i or arm != Arm.PRIVATE
                    self.assertIn(f"{j + 1}:" + ("A=1,B=2" if old else "A=?,B=?"), text.split("Up to")[0])
                    p = (
                        "AAAA"
                        if j == i or arm in (Arm.STABLE, Arm.LIVE)
                        else "BBBB"
                        if arm == Arm.FLIP
                        else "????"
                    )
                    self.assertIn(f"{j + 1}:" + ("A=3,B=4" if v else "A=?,B=?") + ",plan=" + p, text)
        stable = [k for k in turns if "/plan/stable/" in k]
        self.assertEqual(stable, [f"{w.key}/4/plan/stable/{w.changed + 1}"])
