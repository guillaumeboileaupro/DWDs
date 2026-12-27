# SPDX-License-Identifier: GPL-3.0-only
import unittest

from dwds.population import PopulationEntry, total_weight

class PopulationTests(unittest.TestCase):
    def test_weight(self):
        entries = [PopulationEntry("a", 0.001, 2.0), PopulationEntry("b", 0.002, 3.0)]
        self.assertEqual(total_weight(iter(entries)), 5.0)

    def test_invalid_weight(self):
        with self.assertRaises(ValueError):
            PopulationEntry("a", 0.001, -1.0)

    def test_invalid_frequency(self):
        with self.assertRaises(ValueError):
            PopulationEntry("a", 0.0, 1.0)
