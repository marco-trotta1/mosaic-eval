"""The dispatcher sees the two boards and public task rules only."""

import unittest

from exchange.dispatch import assign
from exchange.world import best, suite


class DispatcherTests(unittest.TestCase):
    def test_truth_recovers_optimum_despite_bad_recommendations(self):
        for w in suite("test"):
            first = tuple("%d%d" % c.values for c in w.before().ledgers)
            target = best(w, size=4)
            final = tuple("%d%d" % c.values + "AAAA" for c in w.ledgers)
            decisions = assign(w.rule(4), initial=first, proposals=final)
            self.assertEqual(decisions["dispatch"], target)
            self.assertEqual(decisions["follow"], "AAAA")
            self.assertEqual(decisions["identified"], w.changed + 1)
            self.assertEqual(len(decisions["rotated"]), 3)

    def test_change_detection_uses_only_valid_pairs_and_falls_back_to_vote(self):
        first = ("11", "22", "33", "44")
        proposals = ("11ABBA", "22ABBA", "38BBBA", "44ABBA")
        rule = "Batch B holds 1 workers."
        result = assign(rule, initial=first, proposals=proposals)
        self.assertEqual(result["follow"], "BBBA")
        self.assertEqual(result["dispatch"], "AABA")
        for ambiguous in [("??", "22", "??", "44"), ("17", "22", "33", "44")]:
            result = assign(rule, initial=ambiguous, proposals=proposals)
            self.assertEqual(result["identified"], 0)
            self.assertEqual(result["follow"], "ABBA")
        result = assign(rule, initial=first, proposals=("??????",) * 4)
        self.assertEqual(result["dispatch"], "AAAA")
        self.assertEqual(result["follow"], "????")
        self.assertEqual(result["identified"], 0)

    def test_no_information_matches_public_baseline(self):
        for w in suite("dev"):
            result = assign(w.rule(4), initial=("??",) * 4, proposals=("??????",) * 4)
            self.assertEqual(result["dispatch"], best(w, size=4, public=True))
            self.assertEqual(set(result["rotated"]), {result["dispatch"]})
