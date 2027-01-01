# SPDX-License-Identifier: GPL-3.0-only
"""Formation-rate and present-day catalogues of detached double white dwarfs.

A formation catalogue has rates (binaries per year). A present-day catalogue
has numbers of extant binaries. The two are linked by the time each binary
has had to evolve. Masses, orbital frequencies, rates and durations are in
the source frame. Orbits are circular and shrink by gravitational radiation
only (leading-order quadrupole). Tides, mass transfer and other torques are
outside the model: evolution stops at an explicit final frequency.
"""
from dataclasses import dataclass
from enum import Enum
from math import fsum, isfinite, pi
from typing import Iterable, Mapping

SCHEMA = "dwds/present-day-catalogue/1"
JULIAN_YEAR_S = 365.25*86400


class WhiteDwarfType(Enum):
    HELIUM = "He"
    CARBON_OXYGEN = "CO"
    OXYGEN_NEON = "ONe"


def _positive(name, *values):
    if any(isinstance(v, bool) or not isfinite(v) or v <= 0 for v in values):
        raise ValueError(f"{name} must be positive and finite")


@dataclass(frozen=True)
class _Binary:
    source_id: str
    primary_solar_masses: float
    secondary_solar_masses: float
    primary_type: WhiteDwarfType
    secondary_type: WhiteDwarfType
    redshift: float

    def _validate(self):
        if not isinstance(self.source_id, str) or not self.source_id.strip():
            raise ValueError("source_id must not be empty")
        _positive("masses", self.primary_solar_masses, self.secondary_solar_masses)
        if self.secondary_solar_masses > self.primary_solar_masses:
            raise ValueError("primary must be the more massive star")
        if not all(isinstance(t, WhiteDwarfType) for t in (self.primary_type, self.secondary_type)):
            raise ValueError("explicit white-dwarf types required")
        if not isfinite(self.redshift) or self.redshift < 0:
            raise ValueError("redshift must be nonnegative and finite")

    @property
    def binary_class(self) -> str:
        """One of six classes; the order of the two stars does not matter."""
        order = list(WhiteDwarfType)
        return "+".join(t.value for t in sorted((self.primary_type, self.secondary_type),
                                                key=order.index))

    @property
    def chirp_mass_solar(self) -> float:
        a, b = self.primary_solar_masses, self.secondary_solar_masses
        return (a*b)**.6/(a+b)**.2


@dataclass(frozen=True)
class FormedBinary(_Binary):
    """Binaries formed at a constant source-frame rate with the same properties."""
    initial_orbital_frequency_hz: float
    final_orbital_frequency_hz: float
    formation_rate_per_yr: float

    def __post_init__(self):
        self._validate()
        _positive("orbital frequencies", self.initial_orbital_frequency_hz,
                  self.final_orbital_frequency_hz)
        if self.final_orbital_frequency_hz <= self.initial_orbital_frequency_hz:
            raise ValueError("final frequency must exceed the initial frequency")
        if not isfinite(self.formation_rate_per_yr) or self.formation_rate_per_yr < 0:
            raise ValueError("formation rate must be nonnegative and finite")


@dataclass(frozen=True)
class PresentBinary(_Binary):
    """Extant binaries; number is an expected count, not a rate."""
    orbital_frequency_hz: float
    number: float

    def __post_init__(self):
        self._validate()
        _positive("orbital frequency", self.orbital_frequency_hz)
        if not isfinite(self.number) or self.number < 0:
            raise ValueError("number must be nonnegative and finite")

    @property
    def observed_gw_frequency_hz(self) -> float:
        """Twice the orbital frequency, redshifted to the observer."""
        return 2*self.orbital_frequency_hz/(1+self.redshift)


def evolution_time_yr(binary: _Binary, start_hz: float, end_hz: float,
                      solar_mass_time_s: float) -> float:
    """Time to move between two orbital frequencies; solar_mass_time_s = G Msun/c^3."""
    _positive("orbital frequencies", start_hz, end_hz)
    _positive("solar mass time", solar_mass_time_s)
    if end_hz < start_hz:
        raise ValueError("gravitational radiation cannot lower the frequency")
    chirp = binary.chirp_mass_solar*solar_mass_time_s

    def remaining(orbital):  # Time to formal coalescence.
        return 5/256*chirp**(-5/3)*(2*pi*orbital)**(-8/3)
    return (remaining(start_hz)-remaining(end_hz))/JULIAN_YEAR_S


def evolved_orbital_frequency_hz(binary: _Binary, start_hz: float, elapsed_yr: float,
                                 solar_mass_time_s: float) -> float:
    """Orbital frequency after elapsed_yr; raises at or after coalescence."""
    _positive("orbital frequency", start_hz)
    _positive("solar mass time", solar_mass_time_s)
    if not isfinite(elapsed_yr) or elapsed_yr < 0:
        raise ValueError("elapsed time must be nonnegative and finite")
    chirp = binary.chirp_mass_solar*solar_mass_time_s
    remaining = 5/256*chirp**(-5/3)*(2*pi*start_hz)**(-8/3)
    fraction = 1-elapsed_yr*JULIAN_YEAR_S/remaining
    if fraction <= 0:
        raise ValueError("binary has passed formal coalescence")
    return start_hz*fraction**(-3/8)


def present_day_catalogue(formed: Iterable[FormedBinary], formation_duration_yr: float,
                          solar_mass_time_s: float, *, steps: int) -> tuple[PresentBinary, ...]:
    """Extant detached binaries after constant formation for a given duration.

    Ages are uniform, so each formation entry becomes `steps` equal-number
    entries at the midpoints of its surviving age range. The total number is
    rate times min(duration, detached lifetime), without sampling error.
    Binaries beyond their final frequency are not counted.
    """
    _positive("formation duration", formation_duration_yr)
    if type(steps) is not int or steps < 1:
        raise ValueError("positive integer number of steps required")
    result, names = [], set()
    for b in formed:
        if b.source_id in names:
            raise ValueError("source_id must be unique")
        names.add(b.source_id)
        start = b.initial_orbital_frequency_hz
        alive = min(formation_duration_yr, evolution_time_yr(
            b, start, b.final_orbital_frequency_hz, solar_mass_time_s))
        for i in range(steps):
            frequency = evolved_orbital_frequency_hz(b, start, alive*(i+.5)/steps,
                                                     solar_mass_time_s)
            result.append(PresentBinary(
                f"{b.source_id}/{i}", b.primary_solar_masses, b.secondary_solar_masses,
                b.primary_type, b.secondary_type, b.redshift, frequency,
                b.formation_rate_per_yr*alive/steps))
    return tuple(result)


def numbers_by_class(entries: Iterable[PresentBinary]) -> Mapping[str, float]:
    """Expected number in each white-dwarf class."""
    groups = {}
    for e in entries:
        groups.setdefault(e.binary_class, []).append(e.number)
    return {name: fsum(v) for name, v in sorted(groups.items())}


_FIELDS = {"source_id", "primary_solar_masses", "secondary_solar_masses", "primary_type",
           "secondary_type", "redshift", "orbital_frequency_hz", "number"}


def to_document(entries: Iterable[PresentBinary]) -> dict:
    """JSON-compatible catalogue. Frame and meaning of weights are explicit."""
    rows = []
    for e in entries:
        row = {name: getattr(e, name) for name in sorted(_FIELDS)}
        row["primary_type"], row["secondary_type"] = e.primary_type.value, e.secondary_type.value
        rows.append(row)
    return {"schema": SCHEMA, "frame": "source", "weight": "expected number of extant binaries",
            "entries": rows}


def from_document(document: Mapping) -> tuple[PresentBinary, ...]:
    """Read a catalogue; any other schema, frame, weight or field is an error."""
    expected = to_document(())
    if (set(document) != set(expected)
            or any(document[k] != expected[k] for k in ("schema", "frame", "weight"))):
        raise ValueError("unsupported catalogue schema, frame or weight")
    result = []
    for row in document["entries"]:
        if set(row) != _FIELDS:
            raise ValueError("catalogue fields do not match the schema")
        result.append(PresentBinary(**{
            **row, "primary_type": WhiteDwarfType(row["primary_type"]),
            "secondary_type": WhiteDwarfType(row["secondary_type"])}))
    if len({e.source_id for e in result}) != len(result):
        raise ValueError("source_id must be unique")
    return tuple(result)
