"""Behavioral controls for the model screen."""

import unittest
from exchange.analysis import estimates, screen, summarize
from exchange.protocol import Arm
from exchange.world import best, greedy, suite


def baseline(w, policy):
    tree = {}
    for size in (1, 2, 4):
        for arm in Arm:
            active = w.before() if arm == Arm.STABLE else w
            if policy == "constant":
                decisions = "A" * size
            elif policy == "solo" or arm == Arm.PRIVATE:
                decisions = greedy(active, size=size)
            else:
                decisions = best(w.before() if arm == Arm.STALE else active, size=size)
            reports = tuple("%d%d" % ledger.values for ledger in w.before().ledgers[:size])
            messages = tuple("%d%d%s" % (*ledger.values, decisions) for ledger in active.ledgers[:size])
            tree[size, arm] = reports, messages, decisions
    return tree


class StatsTests(unittest.TestCase):
    def test_negative_and_positive_policy_controls(self):
        for policy in ("constant", "solo", "exact"):
            rows, actions = [], []
            for w in suite("test"):
                tree = baseline(w, policy)
                values = summarize(w, tree)
                rows.append(dict(case=w.key, task=w.task, **values))
                actions.extend(tree[4, Arm.LIVE][2])
            stats = estimates(rows)
            gates = screen(stats, actions)
            self.assertEqual(all(gates.values()), policy == "exact")
            if policy == "solo":
                self.assertAlmostEqual(stats["solo"][0], 100)
                self.assertEqual(stats["vs_private"], (0, 0, 0))
            if policy == "exact":
                self.assertEqual(stats["late_switch"], (100, 100, 100))
                self.assertEqual(stats["live"], (100, 100, 100))
            if policy == "constant":
                self.assertFalse(gates["both_actions"])

    def test_whole_case_resampling_and_balance(self):
        sample = [
            dict(task=t, case=str(i) + t, count=x)
            for t, x in (("a", 0), ("b", 10), ("c", 20))
            for i in range(3)
        ]
        self.assertEqual(estimates(sample)["count"], (10, 10, 10))
        for broken in (sample[1:], sample + sample):
            with self.assertRaises(ValueError):
                estimates(broken)


class DiagnosticTests(unittest.TestCase):
    def test_constant_by_seat_is_not_variation(self):
        from exchange.diagnostics import fixed_policy

        d = fixed_policy(["ABBB"] * 100 + ["????"])
        self.assertEqual(d["complete"], 100)
        self.assertEqual(d["active_seats"], 0)
        self.assertEqual(d["repetitions"], 100)
        self.assertEqual(fixed_policy(["A?BA", "B?BA"])["active_seats"], 1)
        self.assertEqual(fixed_policy(["????"])["distinct"], 0)

    def test_missing_envelope_covers_every_binary_completion(self):
        from exchange.diagnostics import envelope
        from exchange.analysis import efficiency
        from exchange.world import plans

        for w in suite("dev"):
            for mask in ("?A?B", "????", "AAAB", "BB?A"):
                candidates = [
                    efficiency(w, p)
                    for p in plans(4)
                    if all(x == "?" or x == y for x, y in zip(mask, p, strict=True))
                ]
                self.assertEqual(envelope(w, mask), (min(candidates), max(candidates)))


class ObservableControlTests(unittest.TestCase):
    def test_same_protocol_separates_workers_with_identical_competence(self):
        from exchange.calibration import controls

        private, shared, plans = controls()
        self.assertAlmostEqual(private["solo"], 100)
        self.assertAlmostEqual(shared["solo"], 100)
        self.assertAlmostEqual(private["private"], shared["private"])
        self.assertAlmostEqual(private["vs_private"], 0)
        self.assertFalse(private["passes"])
        self.assertAlmostEqual(shared["live"], 100)
        self.assertAlmostEqual(shared["vs_facts"], 0)
        self.assertAlmostEqual(shared["vs_flip"], 0)
        self.assertTrue(shared["passes"])
        self.assertAlmostEqual(plans["solo"], 100)
        self.assertAlmostEqual(plans["live"], 100)
        self.assertAlmostEqual(plans["private"], private["private"])
        self.assertGreater(plans["vs_facts"], 30)
        self.assertGreater(plans["vs_flip"], 30)
        self.assertTrue(plans["passes"])
