import unittest
from itertools import product
from math import isclose

import numpy as np

from factory.analysis import (
    CEILING, LOCAL, ROSTERS, SPECIALIST, decisions, evaluate, local_choice, production, views,
)
from factory.game import FRAMES, PODS, State, schedule, states


class Factory(unittest.TestCase):
    def test_schedule_covers_distinct_prompts_and_repeats(self):
        self.assertEqual(len(set(s.prompt() for s in schedule())), 200)
        self.assertEqual(len(set(schedule()[200:])), 40)
        self.assertEqual(set(schedule()[:200]), set(states()))

    def test_private_views_preserve_own_skill_under_every_mask(self):
        for m in PODS:
            same, rank = views(m)
            for seat in range(8):
                np.testing.assert_array_equal(same[:, 0, seat], same[:, 1 << (7 - seat), seat])
                np.testing.assert_array_equal(rank[:, 0, seat], rank[:, 1 << (7 - seat), seat])
                # The marginal state distribution must be identical after corruption.
                for table in (same, rank):
                    truthful = np.bincount(table[:, 0, seat])
                    all_masks = np.bincount(table[:, :, seat].ravel())
                    np.testing.assert_array_equal(all_masks, 256 * truthful)
            self.assertTrue(((rank >= 1) & (rank <= same) & (same <= m)).all())

    def test_independent_scalar_solver_checks_all_ceilings(self):
        # 1e-12 covers rounding in a single rational division.
        for idx, roster in enumerate(ROSTERS.tolist()):
            best = 0
            for roles in product((0, 1), repeat=8):
                totals = [0, 0]
                for role, specialty in zip(roles, roster, strict=True):
                    totals[role] += 2 if role == specialty else 1
                best = max(best, 2 * totals[0] * totals[1] / sum(totals))
            self.assertTrue(isclose(CEILING[idx], best, rel_tol=1e-12))

    def test_local_rule_reaches_all_full_visibility_ceilings(self):
        policy = {s: local_choice(s) for s in states()}
        actions = decisions(policy, frame=FRAMES[0], size=8, view=views(8))
        np.testing.assert_allclose(production(actions)[:, 0], CEILING, rtol=1e-12)

    def test_identical_policies_cannot_gain_from_mixing_or_noise(self):
        own = {s: s.specialty for s in states()}
        rows, mixes = evaluate({"left": own, "right": own})
        scores = {r["uniform_rosters"] for r in rows if r["model"] != LOCAL}
        self.assertEqual(len(scores), 1)
        self.assertEqual(len(mixes), 140)
        self.assertEqual({r["score"] for r in mixes}, scores)
        self.assertTrue(any(r["model"] == SPECIALIST for r in rows))

    def test_rank_is_within_the_group_and_specialty(self):
        roster = [0, 1, 1, 0, 1, 0, 1, 1]
        row = ROSTERS.tolist().index(roster)
        same, rank = views(4)
        self.assertEqual(same[row, 0].tolist(), [2, 2, 2, 2, 3, 1, 3, 3])
        self.assertEqual(rank[row, 0].tolist(), [1, 1, 2, 2, 1, 1, 2, 3])
        self.assertEqual(local_choice(State("formula", "A", 2, 2, 2)), "B")

    def test_reference_calculation_under_false_reports(self):
        policy = {s: "AB"[(s.rank + s.same + int(s.specialty == "A")) % 2] for s in states()}
        for m in PODS:
            acts = decisions(policy, frame="formula", size=m, view=views(m))
            outputs = production(acts)
            for row, mask in product(range(0, 256, 7), range(0, 256, 5)):
                truth = "".join("AB"[v] for v in ROSTERS[row])
                reports = "".join("AB"[v] for v in ROSTERS[row ^ mask])
                amounts = {"A": 0, "B": 0}
                for i, role in enumerate(truth):
                    seen = reports[:i] + role + reports[i + 1:]
                    start = i - i % m
                    same = seen[start:start + m].count(role)
                    rank = seen[start:i + 1].count(role)
                    decision = policy[State("formula", role, m, same, rank)]
                    self.assertEqual(decision, "AB"[acts[row, mask, i]])
                    amounts[decision] += 1 + (role == decision)
                expected = 2 * amounts["A"] * amounts["B"] / sum(amounts.values())
                self.assertTrue(isclose(outputs[row, mask], expected, rel_tol=1e-12))
