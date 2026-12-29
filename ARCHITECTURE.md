# DWDs - Architecture

## Responsibilities

Detector-independent Galactic and extragalactic double white dwarf population models, with optional LISA observation adapters.

Weighted population catalogues, source model descriptions, aggregate foreground spectra and detector-specific projection adapters.

## Component boundary

Own detector-independent double white dwarf populations, orbital evolution and emitted foregrounds. LISA response is optional through an adapter; classical inference is not part of this package.

The scientific or technical implementation owns its domain contracts and exposes tested interfaces. Data formats may vary by workload but shared schema versions, units, axes and provenance remain explicit. Native implementations use stable data interfaces and are independently validated. Release dependencies are versioned only when compatible artifacts exist; the initial integration contracts do not imply that dependencies have already been released.

## Dependencies

| Repository | Integration role |
| --- | --- |
| [GW-Core](https://github.com/guillaumeboileaupro/GW-Core) | Planned required integration dependency |
| [GW-Sources](https://github.com/guillaumeboileaupro/GW-Sources) | Planned required integration dependency |
| [LISA-TDI](https://github.com/guillaumeboileaupro/LISA-TDI) | Optional adapter or integration |

```mermaid
flowchart TD
  USER[User workflow] --> API[Public or local interface]
  API --> IMPL[DWDs implementation]
  IMPL --> OUT[DWDs results and diagnostics]
  IMPL --> DEP0[GW-Core]
  IMPL --> DEP1[GW-Sources]
  IMPL -. optional .-> OPT0[LISA-TDI]
```

## Execution

Rust-first production on Linux; independent C++20 scientific and CUDA/ROCm backends where justified. Python is a reference, notebook/CLI interface or framework-specific adapter, not the sole production engine. PyO3 binds Rust and pybind11 binds C++; common versioned data contracts, parallel CPU and distributed Slurm/HTCondor task design are required from the start. No unconditional CUDA dependency or silent backend fallback.

Implement population and frequency-bin reductions in Rust, with optional C++/GPU for validated heavy numerical work; retain Python catalog ingestion and plotting interfaces, independent Galactic/extragalactic fixtures.

## Versioning

- Independent semantic-versioned releases.
- Version constraints and schema compatibility tests before adding runtime dependencies.
- Native bindings are optional until their platform builds and numerical checks pass.
- No circular dependency between implementation packages.


## Shared physical constants

Consume [GW-Constants](https://github.com/guillaumeboileaupro/GW-Constants) at a pinned compatible catalog version when physical or detector reference values are needed. Do not introduce local duplicates. Keep explicit model parameters, actual orbits, and historical reproduction fixtures distinct from the universal catalog.
