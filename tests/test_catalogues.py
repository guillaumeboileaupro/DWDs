# SPDX-License-Identifier: GPL-3.0-only
"""Formation and present-day catalogues against separate calculations."""
import json
from math import fsum, pi
import random
import unittest

from dwds.catalogues import (FormedBinary, JULIAN_YEAR_S, PresentBinary, WhiteDwarfType,
                             evolution_time_yr, evolved_orbital_frequency_hz, from_document,
                             numbers_by_class, present_day_catalogue, to_document)
from dwds.frequency_bins import observed_frequency_counts

# IAU 2015 nominal solar mass parameter and the exact speed of light.
SOLAR_TIME = 1.3271244e20/299792458.**3
HE, CO, ONE = WhiteDwarfType


def formed(**changes):
    values = dict(source_id="a", primary_solar_masses=.6, secondary_solar_masses=.3,
                  primary_type=CO, secondary_type=HE, redshift=0.,
                  initial_orbital_frequency_hz=2e-4, final_orbital_frequency_hz=5e-3,
                  formation_rate_per_yr=1e-3)
    return FormedBinary(**{**values, **changes})


class CatalogueTests(unittest.TestCase):
    def test_coalescence_time_matches_peters_separation_form(self):
        # T = 5/256 a^4/(m1 m2 M) in geometric units, with Kepler's law.
        b = formed()
        m1, m2 = .6*SOLAR_TIME, .3*SOLAR_TIME

        def peters(f):
            a = ((m1+m2)/(2*pi*f)**2)**(1/3)
            return 5/256*a**4/(m1*m2*(m1+m2))/JULIAN_YEAR_S
        expected = peters(2e-4)-peters(5e-3)
        self.assertAlmostEqual(evolution_time_yr(b, 2e-4, 5e-3, SOLAR_TIME)/expected, 1, delta=1e-12)

    def test_frequency_matches_numerical_integration(self):
        b = formed()
        k = 96/5*(2*pi)**(8/3)*(b.chirp_mass_solar*SOLAR_TIME)**(5/3)

        def rate(f):
            return k*f**(11/3)
        f, years, n = 1e-3, 1e6, 2000
        h = years*JULIAN_YEAR_S/n
        for _ in range(n):
            a = rate(f)
            c = rate(f+h*a/2)
            d = rate(f+h*c/2)
            f += h*(a+2*c+2*d+rate(f+h*d))/6
        self.assertGreater(f, 1.2e-3)
        self.assertAlmostEqual(evolved_orbital_frequency_hz(b, 1e-3, years, SOLAR_TIME)/f, 1, delta=1e-10)

    def test_number_is_rate_times_surviving_time(self):
        b = formed()
        lifetime = evolution_time_yr(b, 2e-4, 5e-3, SOLAR_TIME)
        for duration in (lifetime/10, lifetime*3):
            total = fsum(e.number for e in present_day_catalogue([b], duration, SOLAR_TIME, steps=50))
            self.assertAlmostEqual(total/(1e-3*min(duration, lifetime)), 1, delta=1e-12)

    def test_band_counts_match_time_in_band(self):
        b = formed(redshift=.5)
        entries = present_day_catalogue([b], 1e12, SOLAR_TIME, steps=20000)
        edges = (4e-4, 6e-4, 1e-3, 2e-3)  # Observed GW frequency.
        counts = observed_frequency_counts(
            ((e.observed_gw_frequency_hz, e.number) for e in entries), edges).weights
        for low, high, count in zip(edges, edges[1:], counts):
            # Source orbital frequency is f_obs (1+z)/2.
            expected = 1e-3*evolution_time_yr(b, low*.75, high*.75, SOLAR_TIME)
            # Each edge displaces at most one entry.
            self.assertLessEqual(abs(count-expected), 2*entries[0].number)

    def test_monte_carlo_births(self):
        b = formed()
        lifetime = evolution_time_yr(b, 2e-4, 5e-3, SOLAR_TIME)
        duration, n, rng = lifetime*1.5, 40000, random.Random(7)
        found = 0
        for _ in range(n):
            age = rng.uniform(0, duration)
            if age < lifetime:
                found += evolved_orbital_frequency_hz(b, 2e-4, age, SOLAR_TIME) < 3e-4
        entries = present_day_catalogue([b], duration, SOLAR_TIME, steps=5000)
        number = fsum(e.number for e in entries if e.orbital_frequency_hz < 3e-4)
        p = number/(1e-3*duration)
        self.assertLess(abs(found/n-p), 5*(p*(1-p)/n)**.5)

    def test_classes_are_exclusive_and_complete(self):
        pairs = [(x, y) for x in WhiteDwarfType for y in WhiteDwarfType]
        entries = [PresentBinary(str(i), .7, .5, x, y, 0., 1e-3, i+1.)
                   for i, (x, y) in enumerate(pairs)]
        numbers = numbers_by_class(entries)
        self.assertEqual(set(numbers), {"He+He", "He+CO", "He+ONe", "CO+CO", "CO+ONe", "ONe+ONe"})
        self.assertEqual(fsum(numbers.values()), 45)
        self.assertEqual(entries[1].binary_class, entries[3].binary_class)

    def test_document_round_trip_and_rejection(self):
        entries = present_day_catalogue([formed()], 1e9, SOLAR_TIME, steps=3)
        document = json.loads(json.dumps(to_document(entries)))
        self.assertEqual(from_document(document), entries)
        for change in ({"frame": "observer"}, {"weight": "formation rate per year"},
                       {"schema": "other"}, {"entries": [{"source_id": "x"}]},
                       {"entries": document["entries"]*2}):
            with self.assertRaises(ValueError):
                from_document({**document, **change})

    def test_invalid_input(self):
        for change in (dict(secondary_solar_masses=.7), dict(redshift=-.1),
                       dict(final_orbital_frequency_hz=1e-4), dict(formation_rate_per_yr=-1.),
                       dict(primary_type="CO"), dict(source_id=" ")):
            with self.assertRaises(ValueError):
                formed(**change)
        b = formed()
        with self.assertRaises(ValueError):
            evolved_orbital_frequency_hz(b, 1e-3, 1e12, SOLAR_TIME)
        with self.assertRaises(ValueError):
            evolution_time_yr(b, 2e-3, 1e-3, SOLAR_TIME)
        with self.assertRaises(ValueError):
            present_day_catalogue([b, b], 1e9, SOLAR_TIME, steps=2)


if __name__ == "__main__":
    unittest.main()
