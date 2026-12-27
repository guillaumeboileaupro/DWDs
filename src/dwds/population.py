# SPDX-License-Identifier: GPL-3.0-only
from dataclasses import dataclass
from math import fsum, isfinite
from typing import Iterable


@dataclass(frozen=True)
class PopulationEntry:
    source_id: str
    orbital_frequency_hz: float
    weight: float

    def __post_init__(self) -> None:
        if not self.source_id.strip():
            raise ValueError("source_id must not be empty")
        if not isfinite(self.orbital_frequency_hz) or self.orbital_frequency_hz <= 0:
            raise ValueError("orbital frequency must be positive and finite")
        if not isfinite(self.weight) or self.weight < 0:
            raise ValueError("population weight must be nonnegative and finite")


def total_weight(entries: Iterable[PopulationEntry]) -> float:
    return fsum(entry.weight for entry in entries)
