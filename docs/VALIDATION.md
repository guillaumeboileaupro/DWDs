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

## Implemented numerical reference and current limitations

- DWD-03.1 / DWD-03.2: tests check edge inclusion, weight conservation with out-of-band populations, per-Hz normalization, compensated summation and invalid data. The algorithm retains O(number of bins) accumulator memory.
- Limitations: input frequencies must already be observed GW frequencies; there is no cosmological formation integral, flux or PSD normalization, directional projection or sampling uncertainty estimate yet.

## Spectral research reference

- DWD-03.2 / DWD-05.1: Eq. (26) of [Boileau et al., MNRAS 2021](https://doi.org/10.1093/mnras/stab2575) is verified against direct evaluation, reference-frequency normalization and an extreme-ratio fixture. The input coefficient A is not the amplitude at the reference frequency. No Galactic modulation or physical formation integral is implied.
- Extragalactic population research reference: [Gravitational-Wave Background from Extragalactic Double White Dwarfs for LISA](https://arxiv.org/abs/2506.18390).

## Formation and present-day catalogues (DWD-01.1)

`dwds.catalogues` keeps formation rates (binaries per year) separate from present-day numbers. Masses, rates, durations and orbital frequencies are in the source frame. The observed gravitational-wave frequency is 2 f_orb/(1+z). The caller supplies G Msun/c^3 in seconds.

| Check | Separate reference |
| --- | --- |
| Evolution time | Peters formula in separation form with Kepler's law, relative 1e-12 |
| Frequency after a given time | Fourth-order Runge-Kutta integration, relative 1e-10 |
| Total number | Rate times the smaller of formation duration and detached lifetime, relative 1e-12 |
| Number in observed bands | Rate times the time in each band, including redshift, within one catalogue entry per edge |
| Population | 40,000 random births, five standard errors |
| Classes | The nine ordered type pairs give six exclusive classes with conserved weight |

Limits: numerical fixture; circular detached binaries, gravitational radiation only, constant formation rate and explicit final frequency. Tides, mass transfer, metallicity and population synthesis are not modelled.
