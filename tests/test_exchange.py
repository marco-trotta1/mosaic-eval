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
        self.assertEqual(sum(payout(w,"ABA")), 17)
        new = Ledger(7,5,11,2)
        self.assertEqual(new.text(),record["correction"]["ledger"])
        updated = replace(w,ledgers=(*w.ledgers[:2], new, w.ledgers[3]))
        self.assertEqual(best(updated,size=3), record["best_after"])
        self.assertEqual(sum(payout(updated,record["best_after"])),record["best_earnings"])
        self.assertEqual(list(payout(updated,"".join(record["actions"]))),record["earned"])

    def test_independent_scores(self):
        for w in suite("dev"):
            for n in (1,2,4):
                for p in map("".join, product("AB?",repeat=n)):
                    for i, choice in enumerate(p):
                        points = 0 if choice == "?" else w.ledgers[i].values["AB".index(choice)]
                        if n > 1 and points:
                            if w.task == Task.FREIGHT:
                                dock = w.docks[i]["AB".index(choice)]
                                if any(j!=i and c!="?" and w.docks[j]["AB".index(c)]==dock for j,c in enumerate(p)):
                                    points = 0
                            elif w.task == Task.GRID and i:
                                need = choice if w.links[i]=="S" else ("B" if choice=="A" else "A")
                                if p[i-1]!=need:
                                    points = 0
                            elif w.task == Task.BATCH and choice=="B" and p.count("B")>=min(n,w.quota+1):
                                points = 0
                        self.assertEqual(payout(w,p)[i],points,(w.key,p,i))

    def test_no_private_optimum(self):
        for w in suite("test"):
            scores=[sum(payout(w,p)) for p in plans(4)]
            self.assertEqual(scores.count(max(scores)),1)
            self.assertGreaterEqual(max(scores)-sum(payout(w,greedy(w,size=4))),3)
