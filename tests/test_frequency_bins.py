# SPDX-License-Identifier: GPL-3.0-only
import math
import unittest

from dwds.frequency_bins import observed_frequency_counts


class BinTests(unittest.TestCase):
    def test_boundaries_and_closure(self):
        rows = [(0.5,1),(1,2),(1.5,3),(2,4),(4,5),(5,6)]
        result = observed_frequency_counts(iter(rows), [1,2,4])
        self.assertEqual(result.weights, (5,9))
        self.assertEqual((result.below,result.above), (1,6))
        self.assertEqual(sum(result.weights)+result.below+result.above, 21)
        self.assertEqual(result.densities_per_hz(), (5,4.5))

    def test_empty(self):
        result = observed_frequency_counts([], [0,1,2])
        self.assertEqual(result.weights, (0,0))
        self.assertEqual((result.below,result.above), (0,0))

    def test_compensated_sum(self):
        rows = ((1, w) for w in [1e16,1,1,1,1])
        self.assertEqual(observed_frequency_counts(rows,[0,2]).weights, (1e16+4,))

    def test_invalid(self):
        for edges in ([], [0,0], [1,0], [0,math.nan]):
            with self.assertRaises(ValueError):
                observed_frequency_counts([], edges)
        for row in ((0,1),(1,-1),(math.nan,2),(1,math.inf)):
            with self.assertRaises(ValueError):
                observed_frequency_counts([row],[0,2])
