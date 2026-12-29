# DWDs - Development plan

## 1. DWD-01 - Define population catalogue schema

Specify binary parameters, population weights, reference frames, completeness and provenance.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 2. DWD-02 - Implement population and waveform interfaces

Develop documented physical distributions and source models, with explicit reproducible sampling.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 3. DWD-03 - Develop aggregate foreground spectra

Evaluate population normalization, spectral aggregation and uncertainty on controlled populations.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 4. DWD-04 - Implement LISA adapter

Project detector-independent signals using documented response conventions; keep the population library usable without LISA.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 5. DWD-05 - Validate and benchmark population calculations

Compare reference calculations, weights, spectra, sampling error and memory scaling.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 6. DWD-06 - Deliver user workflows

Provide small synthetic catalogues, CLI and notebooks; keep large data external and identified.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## Release sequence

1. Qualify the initial interface and independent synthetic fixtures.
2. Implement the domain-specific functionality and compare against documented references.
3. Integrate compatible dependency releases with contract tests.
4. Qualify Linux distribution artifacts and document limitations.

## Implementation sequence and acceptance

Own detector-independent double white dwarf populations, orbital evolution and emitted foregrounds. LISA response is optional through an adapter; classical inference is not part of this package.

Start with contracts and independently runnable synthetic fixtures. Implement model families in isolation; integrate only compatible interfaces. Run scientific reference comparisons separately from software checks.

| Checkpoint | Parent | Work | Acceptance evidence |
| --- | --- | --- | --- |
| DWD-01.1 | DWD-01 | Define weighted formation and present-day catalogues | Distinguish formation rates, extant binaries, source and observed frequencies, white-dwarf types and weights. Validate units and mutually exclusive classification. |
| DWD-02.1 | DWD-02 | Develop population formation and binary-evolution interfaces | Keep alternative population synthesis models distinct. Record formation history, metallicity, initial mass normalization and delay distributions; test controlled scenarios. |
| DWD-02.2 | DWD-02 | Develop orbital evolution and spectral emission | Separate detached circular systems from interacting systems. Define Roche-limit, transfer and tidal model domains; test valid limiting cases and termination. |
| DWD-03.1 | DWD-03 | Develop extragalactic foreground integrals | Integrate weighted populations over redshift, formation history and source spectra; check contributions by class, redshift and model scenario close to the total. |
| DWD-03.2 | DWD-03 | Develop Galactic and directional population spectra | Separate spatial distribution, intrinsic population spectral output and detector-time modulation; test sky-map normalization and weights. |
| DWD-05.1 | DWD-05 | Validate phenomenological spectrum fits | Test smooth spectral shape normalization, knee and asymptotic slopes, convergence with sample size, uncertainty and comparisons to independent scientific references. |
| DWD-05.2 | DWD-05 | Provide population sensitivity experiments | Vary one physical assumption at a time and document effects on spectra and uncertainty; distinguish signal detectability from parameter identifiability. |

Record the exact test command, input/model versions, expected quantities and tolerance rationale in the validation documentation. Mark a checkpoint complete only when its required evidence exists.

## Native production gate

Rust-first production on Linux; independent C++20 scientific and CUDA/ROCm backends where justified. Python is a reference, notebook/CLI interface or framework-specific adapter, not the sole production engine. PyO3 binds Rust and pybind11 binds C++; common versioned data contracts, parallel CPU and distributed Slurm/HTCondor task design are required from the start. No unconditional CUDA dependency or silent backend fallback.

Implement population and frequency-bin reductions in Rust, with optional C++/GPU for validated heavy numerical work; retain Python catalog ingestion and plotting interfaces, independent Galactic/extragalactic fixtures.

1. Inventory validated reference kernels and boundary contracts.
2. Implement independent Rust production libraries and C++ scientific/GPU kernels by demonstrated need; expose safe PyO3/pybind11 adapters.
3. Compare against Python/reference physics using versioned constants, data, seeds and tolerances.
4. Measure parallel scaling, memory, deterministic CPU behavior and supported GPU/HPC execution through GW-Compute; preserve Linux-only qualification.

Python-only implementation is not production completion.
