# SPDX-License-Identifier: GPL-3.0-only
"""Phenomenological Galactic DWD energy-density spectrum (not a population solver)."""
from math import exp, isfinite, log, log1p


def broken_power_omega(frequency_hz: float, reference_hz: float,
                       amplitude: float, slope: float,
                       denominator_amplitude: float, denominator_slope: float) -> float:
    """Omega(f)=A*(f/f_ref)^alpha/(1+B*(f/f_ref)^beta).

    Eq. (26), Boileau et al. (2021), arXiv:2105.04283v2.
    A and B are dimensionless model coefficients; A is not Omega(f_ref).
    Reference frequency and coefficients must be supplied, not inferred
    from a specific instrument or catalogue.
    """
    if not all(isfinite(x) and x > 0 for x in (frequency_hz, reference_hz)):
        raise ValueError("frequencies must be positive and finite")
    if not all(isfinite(x) and x >= 0 for x in (amplitude,denominator_amplitude)):
        raise ValueError("amplitudes must be nonnegative and finite")
    if not all(isfinite(x) for x in (slope,denominator_slope)):
        raise ValueError("slopes must be finite")
    if amplitude == 0:
        return 0.0
    x = log(frequency_hz)-log(reference_hz)
    numerator = log(amplitude)+slope*x
    if denominator_amplitude:
        value = log(denominator_amplitude)+denominator_slope*x
        log_denominator = max(value,0)+log1p(exp(-abs(value)))
    else:
        log_denominator = 0.0
    try:
        result = exp(numerator-log_denominator)
    except OverflowError as exc:
        raise ValueError("Omega is outside floating-point range") from exc
    if not isfinite(result):
        raise ValueError("Omega is outside floating-point range")
    return result
