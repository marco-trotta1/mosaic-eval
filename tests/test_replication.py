import unittest

from mosaic.replicate import SEEDS, sign_test, trial
from mosaic.tasks import SEEDS as PILOT


class Replication(unittest.TestCase):
    def test_balanced_order_and_no_overlap(self):
        self.assertFalse(set(SEEDS) & set(PILOT))
        for seed in SEEDS:
            prompts = []
            result = trial(seed, lambda p: prompts.append(p) or "A")
            self.assertEqual(len(prompts), 24)
            self.assertEqual(result["live_units"], result["guided_units"])
            self.assertEqual("8=A" in prompts[8] and "1=A 2=A" in prompts[8], bool(seed % 2))

    def test_exact_sign_tail_includes_observed_outcome(self):
        self.assertEqual(sign_test(wins=0, losses=0), 1)
        self.assertAlmostEqual(sign_test(wins=1, losses=7), 18 / 256)
        self.assertAlmostEqual(sign_test(wins=32, losses=0), 2 / 2**32, places=12)
