# Validation

`PopulationEntry` validates basic weighted catalogue records; `total_weight` aggregates iterable weights without materializing a new list.

| Qualification | Evidence |
| --- | --- |
| Contract tests | Valid and invalid inputs, units, dimensions and schema compatibility. |
| Numerical checks | Explicit reference equations or calculations, independent fixtures and tolerances. |
| Integration | Versioned dependencies and reproducible end-to-end examples. |
| Performance | Input size, CPU/GPU model, wall time, peak memory, precision and scaling. |
| Release | Linux installation, artifact integrity and documented limitations. |

## Domain-specific checks

- DWD-01: Specify binary parameters, population weights, reference frames, completeness and provenance.
- DWD-02: Develop documented physical distributions and source models, with explicit reproducible sampling.
- DWD-03: Evaluate population normalization, spectral aggregation and uncertainty on controlled populations.
- DWD-04: Project detector-independent signals using documented response conventions; keep the population library usable without LISA.
- DWD-05: Compare reference calculations, weights, spectra, sampling error and memory scaling.
- DWD-06: Provide small synthetic catalogues, CLI and notebooks; keep large data external and identified.

Scientific results and performance targets are not established by documentation or contract tests alone.
