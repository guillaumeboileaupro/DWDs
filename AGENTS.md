# DWDs - Development guide

## Scope

Detector-independent Galactic and extragalactic double white dwarf population models, with optional LISA observation adapters.

## Ownership and interface boundaries

Own detector-independent double white dwarf populations, orbital evolution and emitted foregrounds. LISA response is optional through an adapter; classical inference is not part of this package.

## Working on this repository

- Keep domain responsibilities and interface contracts explicit.
- Maintain documented units, parameter conventions, error handling and validation fixtures.
- Add tests for changed behavior and boundary conditions.
- For numerical changes, record reference comparisons and tolerances.
- For optimization changes, compare elapsed time, peak memory and numerical agreement.
- Keep dependency releases and contracts compatible with their documented versions.

## Development sequence

1. Select a task and checkpoint in [TODO.md](TODO.md); read its acceptance criteria in [DEV_PLAN.md](DEV_PLAN.md).
2. Define input/output contracts, units, supported domain, failure states and the smallest independent fixture before implementing behavior.
3. Keep optional backends independently installable. Compare scientifically meaningful outputs using an independently justified tolerance; record runtime and peak memory for performance changes.
4. Extend tests for normal, boundary and invalid cases. Distinguish contract fixtures from physical reference results. Update the matching task only when evidence exists.

## Domain priorities

- DWD-01.1: Define weighted formation and present-day catalogues.
- DWD-02.1: Develop population formation and binary-evolution interfaces.
- DWD-02.2: Develop orbital evolution and spectral emission.
- DWD-03.1: Develop extragalactic foreground integrals.
- DWD-03.2: Develop Galactic and directional population spectra.
- DWD-05.1: Validate phenomenological spectrum fits.
- DWD-05.2: Provide population sensitivity experiments.

## Checks

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

See [requirements](SPECIFICATIONS.md), [architecture](ARCHITECTURE.md) and [validation](docs/VALIDATION.md).

## Native production and shared constants (architecture decision 2026-12-27)

Rust-first production on Linux; independent C++20 scientific and CUDA/ROCm backends where justified. Python is a reference, notebook/CLI interface or framework-specific adapter, not the sole production engine. PyO3 binds Rust and pybind11 binds C++; common versioned data contracts, parallel CPU and distributed Slurm/HTCondor task design are required from the start. No unconditional CUDA dependency or silent backend fallback.

Implement population and frequency-bin reductions in Rust, with optional C++/GPU for validated heavy numerical work; retain Python catalog ingestion and plotting interfaces, independent Galactic/extragalactic fixtures.

Use a pinned GW-Constants catalog for production physical literals; do not replace independent reference tests, versioned historical inputs or adjustable model parameters. New numerical production work must include a native path and independent equivalence, resource and deployment checks. Existing Python implementations remain references until corresponding native gates pass.
