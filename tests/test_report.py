import unittest
from itertools import product

from mosaic.audit import score
from mosaic.report import compare, estimates
from mosaic.tasks import SIZES, Channel, Task, generate, guidance, ideal_actions


class Estimates(unittest.TestCase):
    def test_paired_effect_cancels_shared_difficulty(self):
        trials = []
        seeds = [1, 2, 3, 4]
        for seed, task, size, channel in product(seeds, Task, SIZES, Channel):
            world = generate(seed=seed, task=task)
            board = guidance(world, size=size)
            success = seed % 2 == 0
            if size == 8:
                success = channel != Channel.SILENT
            actions = ideal_actions(world, board=board) if success else "?" * size
            trials.append(score(world, model="fixture", channel=channel,
                                sent=board, actions=actions, tokens=0))
        stats = estimates(trials, seeds=seeds)
        from dataclasses import replace
        twin = [replace(t, model="copy") for t in trials]
        self.assertEqual(compare(trials + twin, seeds=seeds, models=["fixture","copy"]),
                         ["| fixture | copy | +0.0 | [0.0, 0.0] |"])
        for task in ["all", *Task]:
            self.assertEqual(stats["fixture", task, 2, "peer_pp"], (0, 0, 0))
            self.assertEqual(stats["fixture", task, 8, "peer_pp"], (100, 100, 100))
            self.assertEqual(stats["fixture", task, 8, "pp_per_doubling_2_to_8"], (50, 50, 50))
            self.assertEqual(stats["fixture", task, 8, "units"], (8, 8, 8))


if __name__ == "__main__":
    unittest.main()
