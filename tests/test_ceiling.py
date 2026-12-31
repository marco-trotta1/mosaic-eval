"""Check the paired ceiling by a separate exhaustive search."""

from itertools import product
import unittest

from exchange.analysis import efficiency
from exchange.ceiling import bounds
from exchange.world import Task, generate, plans, suite


class CeilingTests(unittest.TestCase):
    def test_upper_bound_is_attainable_and_tight(self):
        for w in suite("dev"):
            old = w.before()
            result = bounds(w)
            for alphabet, field in (("AB", "binary"), ("AB?", "ceiling")):
                choices = list(map("".join, product(alphabet, repeat=4)))
                scores = [
                    (efficiency(old, a) + efficiency(w, b)) / 2
                    for a in choices
                    for b in choices
                    if all(a[i] == b[i] for i in range(4) if i != w.changed)
                ]
                self.assertAlmostEqual(max(scores), result[field])
            a, b = result["before"], result["after"]
            self.assertTrue(all(a[i] == b[i] for i in range(4) if i != w.changed))
            self.assertAlmostEqual((efficiency(old, a) + efficiency(w, b)) / 2, result["ceiling"])
            self.assertLess(result["binary"], 100)

    def test_missing_truck_can_avoid_a_collision(self):
        w = generate(Task.FREIGHT, seed=62008, revision=True)
        scores = bounds(w)
        self.assertGreater(scores["current_max"], 100)
        self.assertGreater(scores["prior_max"], 100)
        self.assertGreater(scores["ceiling"], scores["binary"])
        self.assertAlmostEqual(max(efficiency(w, p) for p in plans(4)), 100)
