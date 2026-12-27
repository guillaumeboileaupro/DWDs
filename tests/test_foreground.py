# SPDX-License-Identifier: GPL-3.0-only
import unittest

from dwds.foreground import broken_power_omega


class ForegroundTests(unittest.TestCase):
    def test_reference_amplitude(self):
        self.assertAlmostEqual(broken_power_omega(2,2,6,1,2,-3),2)

    def test_direct_and_limits(self):
        for f in (.1,1,10):
            self.assertAlmostEqual(broken_power_omega(f,1,3,-2,2,-3),
                                   3*f**-2/(1+2*f**-3))
        # Equal steep numerator and denominator: the extreme ratio stays finite.
        self.assertAlmostEqual(broken_power_omega(1e-200,1,3,-4,2,-4),1.5,delta=1e-12)

    def test_invalid(self):
        for args in ((0,1,3,1,2,-3),(1,1,3,1,-2,-3),(1,0,3,1,2,-3)):
            with self.assertRaises(ValueError):
                broken_power_omega(*args)
