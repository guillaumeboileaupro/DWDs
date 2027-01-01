# SPDX-License-Identifier: GPL-3.0-only
"""Deterministic weighted double white dwarf fixture with machine-readable evidence.

    python -m dwds.population_evidence OUTPUT_DIRECTORY [--seed SEED]

A synthetic numerical fixture for notebooks. One chirp mass, one birth
frequency, a constant birth rate and arbitrary weights are assumed. It is not
a Galactic or extragalactic population model. All results are source counts;
none is a strain spectrum.
"""
import argparse
import hashlib
from importlib.metadata import PackageNotFoundError, version
import json
from math import fsum, pi, sqrt
from pathlib import Path
import platform
import random

from .foreground import broken_power_omega
from .frequency_bins import observed_frequency_counts
from .population import PopulationEntry, total_weight

SCHEMA = "dwds/population-evidence/1"
FORMED = 40000                       # formation catalogue entries per component
COMPONENTS = {"galactic": 0., "extragalactic_shell": 1.}  # redshift
MEAN_WEIGHT = {"galactic": 500., "extragalactic_shell": 2e6}
CHIRP_TIME_S = 1.3e-6                # G M_c/c^3 for about 0.26 solar masses
BIRTH_GW_HZ, MERGER_GW_HZ = 2e-4, 3e-2  # source frame
FORMATION_TIME_FACTOR = 1.25         # birth epoch span over time to merger
OBSERVATION_S = 1.2e8                # sets the frequency resolution only
EDGES_HZ = tuple(1e-4*10**(i/5) for i in range(1, 11))
# Acceptance limits, chosen before evaluation: compensated sums of 4e4 terms,
# and five standard errors for sampled counts.
ROUNDOFF, STANDARD_ERRORS = 1e-12, 5.


def _rate_constant():
    """k in df/dt = k f^(11/3), leading gravitational-wave emission."""
    return 96/5*pi**(8/3)*CHIRP_TIME_S**(5/3)


def _evolution_time(start_hz, end_hz):
    return 3/(8*_rate_constant())*(start_hz**(-8/3)-end_hz**(-8/3))


def _present_frequency(age_s):
    """Source-frame GW frequency after an age, or None after merger."""
    remaining = _evolution_time(BIRTH_GW_HZ, MERGER_GW_HZ)-age_s
    if remaining <= 0:
        return None
    return (MERGER_GW_HZ**(-8/3)+8*_rate_constant()/3*remaining)**(-3/8)


def _expected_fraction(low_hz, high_hz):
    """Fraction of formed systems now in a source-frame band, constant birth rate."""
    low, high = (min(max(x, BIRTH_GW_HZ), MERGER_GW_HZ) for x in (low_hz, high_hz))
    span = FORMATION_TIME_FACTOR*_evolution_time(BIRTH_GW_HZ, MERGER_GW_HZ)
    return _evolution_time(low, high)/span


def _occupancy(observed_hz, rate_per_s, redshift):
    """Expected sources per frequency resolution element 1/T at one frequency."""
    f = observed_hz*(1+redshift)
    return rate_per_s/(_rate_constant()*f**(11/3))*(1+redshift)/OBSERVATION_S


def build(seed: int):
    """Return (content by file name, evidence dictionary)."""
    if type(seed) is not int or not 0 <= seed < 2**53:
        raise ValueError("nonnegative integer seed below 2^53 required")
    rng = random.Random(seed)
    span = FORMATION_TIME_FACTOR*_evolution_time(BIRTH_GW_HZ, MERGER_GW_HZ)
    histogram, sample, measurements = {"edges_hz": list(EDGES_HZ)}, [], {}
    closure = partition = formation = deviation = 0.
    for name, redshift in COMPONENTS.items():
        formed_weight, merged, present = [], [], []
        for i in range(FORMED):
            weight = MEAN_WEIGHT[name]*rng.uniform(.5, 1.5)
            age = rng.uniform(0., span)
            source_hz = _present_frequency(age)
            formed_weight.append(weight)
            if source_hz is None:
                merged.append(weight)
                continue
            entry = PopulationEntry(f"{name}-{i:05d}", source_hz/2, weight)
            # Observed GW frequency: twice the orbital one, lowered by redshift.
            present.append((entry, 2*entry.orbital_frequency_hz/(1+redshift)))
            if len(present) <= 50:
                sample.append({"id": entry.source_id, "component": name, "age_s": age,
                               "orbital_frequency_source_hz": entry.orbital_frequency_hz,
                               "gw_frequency_observed_hz": present[-1][1],
                               "weight": weight, "redshift": redshift})
        total = total_weight(entry for entry, _ in present)
        rate = fsum(formed_weight)/span
        counts = observed_frequency_counts(((f, e.weight) for e, f in present), EDGES_HZ)
        # Fixture rule: isolated sources have an expected occupancy below one.
        resolved_ids = {e.source_id for e, f in present if _occupancy(f, rate, redshift) < 1}
        resolved, unresolved = (observed_frequency_counts(
            ((f, e.weight) for e, f in present if (e.source_id in resolved_ids) == flag), EDGES_HZ)
            for flag in (True, False))
        closure = max(closure, abs(fsum((*counts.weights, counts.below, counts.above))/total-1))
        formation = max(formation, abs((total+fsum(merged))/fsum(formed_weight)-1))
        partition = max(partition, max(abs(r+u-c)/total for r, u, c in zip(
            (*resolved.weights, resolved.below, resolved.above),
            (*unresolved.weights, unresolved.below, unresolved.above),
            (*counts.weights, counts.below, counts.above))))
        # Independent expectation from the constant birth rate. The sampling
        # error follows from the second moment of the weights.
        bounds = (0., *EDGES_HZ, MERGER_GW_HZ)
        fractions = [_expected_fraction(a*(1+redshift), b*(1+redshift))
                     for a, b in zip(bounds[:-1], bounds[1:])]
        mean, second = MEAN_WEIGHT[name], MEAN_WEIGHT[name]**2*(1+1/12)
        for value, p in zip((counts.below, *counts.weights, counts.above), fractions):
            sigma = sqrt(FORMED*(p*second-(p*mean)**2))
            # Nearly empty bins are not Gaussian; they are only reported.
            if FORMED*p >= 25:
                deviation = max(deviation, abs(value-FORMED*p*mean)/sigma)
        histogram[name] = {
            "expected_source_count": list(counts.weights), "below": counts.below,
            "above": counts.above, "count_per_hz": list(counts.densities_per_hz()),
            "constant_rate_prediction": [FORMED*p*mean for p in fractions[1:-1]],
            "entries": [sum(a <= f < b for _, f in present)
                        for a, b in zip(EDGES_HZ[:-1], EDGES_HZ[1:])],
            "resolved_count": list(resolved.weights), "unresolved_count": list(unresolved.weights),
            "resolved_fraction": [r/c if c else None
                                  for r, c in zip(resolved.weights, counts.weights)]}
        measurements[name] = {
            "formed_count": fsum(formed_weight), "merged_count": fsum(merged),
            "present_count": total, "resolved_count": fsum(
                (*resolved.weights, resolved.below, resolved.above)),
            "effective_entries": total**2/fsum(e.weight**2 for e, _ in present)}
    f = [1e-4*10**(i/10) for i in range(21)]
    omega = [broken_power_omega(v, 1e-3, 2e-12, -2., 1., -3.) for v in f]
    direct = max(abs(o/(2e-12*(v/1e-3)**-2/(1+(v/1e-3)**-3))-1) for v, o in zip(f, omega))
    checks = {
        "histogram_weight_closure_error": (closure, ROUNDOFF),
        "formation_closure_error": (formation, ROUNDOFF),
        "resolved_partition_error": (partition, ROUNDOFF),
        "foreground_formula_error": (direct, ROUNDOFF),
        "constant_rate_count_max_standard_errors": (deviation, STANDARD_ERRORS)}
    config = {"seed": seed, "rng": "Python random.Random (MT19937)", "formed_entries": FORMED,
              "redshift": COMPONENTS, "mean_weight": MEAN_WEIGHT,
              "weight_distribution": "uniform in [0.5, 1.5] times the mean",
              "chirp_time_s": CHIRP_TIME_S, "birth_gw_hz": BIRTH_GW_HZ,
              "merger_gw_hz": MERGER_GW_HZ, "formation_span_s": span,
              "observation_s": OBSERVATION_S,
              "foreground": {"reference_hz": 1e-3, "amplitude": 2e-12, "slope": -2.,
                             "denominator_amplitude": 1., "denominator_slope": -3.}}
    files = {"histogram.json": histogram, "catalogue_sample.json": sample,
             "foreground.json": {"frequency_hz": f, "omega": omega}}
    return files, _evidence(config, checks, measurements)


def _version(name):
    try:
        return version(name)
    except PackageNotFoundError:
        return "not installed"


def _evidence(config, checks, measurements):
    evidence = {
        "schema": SCHEMA, "qualification": "numerical fixture", "configuration": config,
        "configuration_sha256": hashlib.sha256(
            json.dumps(config, sort_keys=True).encode()).hexdigest(),
        "environment": {**{name: _version(name) for name in ("dwds",)},
                        "python": platform.python_version(), "machine": platform.machine()},
        "checks": {name: {"value": value, "limit": limit, "passed": bool(value <= limit)}
                   for name, (value, limit) in checks.items()},
        "measurements": measurements,
    }
    evidence["passed"] = all(c["passed"] for c in evidence["checks"].values())
    return evidence


def write(directory: Path, seed: int) -> dict:
    """Write into a new directory; an existing one is never modified."""
    files, evidence = build(seed)
    directory = Path(directory)
    directory.mkdir(parents=True)
    evidence["files_sha256"] = {}
    for name, content in files.items():
        (directory/name).write_text(
            json.dumps(content, indent=1, allow_nan=False)+"\n", encoding="ascii")
        evidence["files_sha256"][name] = hashlib.sha256((directory/name).read_bytes()).hexdigest()
    (directory/"evidence.json").write_text(
        json.dumps(evidence, indent=2, sort_keys=True, allow_nan=False)+"\n", encoding="ascii")
    return evidence


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("directory", type=Path)
    parser.add_argument("--seed", type=int, default=20270101)
    args = parser.parse_args(argv)
    evidence = write(args.directory, args.seed)
    print(json.dumps(evidence, indent=2, sort_keys=True))
    return 0 if evidence["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
