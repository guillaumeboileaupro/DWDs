# SPDX-License-Identifier: GPL-3.0-only
"""Weighted instantaneous counts on an explicitly observed GW frequency grid."""
from bisect import bisect_right
from dataclasses import dataclass
from math import isfinite
from typing import Iterable, Sequence


@dataclass(frozen=True)
class FrequencyBinCounts:
    edges_hz: tuple[float, ...]
    weights: tuple[float, ...]
    below: float
    above: float

    def densities_per_hz(self) -> tuple[float, ...]:
        """Convert counts to counts/Hz, not event rates or strain spectra."""
        edges = self.edges_hz
        return tuple(w/(b-a) for w,a,b in zip(self.weights, edges[:-1], edges[1:]))


def _edges(edges_hz: Sequence[float]) -> tuple[float, ...]:
    edges = tuple(edges_hz)
    if len(edges) < 2 or any(not isfinite(x) or x < 0 for x in edges):
        raise ValueError("expected at least two finite nonnegative edges")
    if any(b <= a for a,b in zip(edges, edges[1:])):
        raise ValueError("edges must increase strictly")
    return edges


def observed_frequency_counts(
    entries: Iterable[tuple[float, float]], edges_hz: Sequence[float],
) -> FrequencyBinCounts:
    """Accumulate (observed GW frequency in Hz, population multiplicity).

    Bins are half-open [lo, hi), except the final upper edge is included.
    Underflow and overflow counts are returned separately. Source-frame or
    orbital frequencies must be converted before calling this function.
    Memory grows with the number of bins, not the catalogue length.
    """
    edges = _edges(edges_hz)
    # Two additional accumulators retain out-of-band population weights.
    sums = [0.0]*(len(edges)+1)
    corrections = [0.0]*len(sums)
    for frequency, weight in entries:
        if not isfinite(frequency) or frequency <= 0:
            raise ValueError("observed frequency must be positive and finite")
        if not isfinite(weight) or weight < 0:
            raise ValueError("population multiplicity must be nonnegative and finite")
        index = bisect_right(edges, frequency)
        if frequency == edges[-1]:
            index -= 1
        # Compensated summation for a stream of nonnegative weights.
        y = weight-corrections[index]
        total = sums[index]+y
        if not isfinite(total):
            raise ValueError("accumulated weight outside floating-point range")
        corrections[index] = (total-sums[index])-y
        sums[index] = total
    return FrequencyBinCounts(edges, tuple(sums[1:-1]), sums[0], sums[-1])
