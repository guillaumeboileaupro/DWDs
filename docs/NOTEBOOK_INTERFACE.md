# Notebook interface

This page lists the DWDs interfaces that scientific notebooks can use, the evidence available for them and what remains unqualified. Notebooks call these functions; they do not reimplement them.

## Installation

DWDs has no published release. Pin a full commit SHA and record it with the notebook output:

```bash
python -m pip install "dwds @ git+https://github.com/guillaumeboileaupro/DWDs.git@<commit>"
```

The package has no dependency (Python 3.10 or later) and no native backend.

## Reproducible evidence

```bash
python -m dwds.population_evidence results/dwds --seed 20270101
```

The command creates a new directory, prints the evidence and exits with status 1 if a check fails. It needs no network, about one second and 60 MB of memory.

| File | Content |
| --- | --- |
| `evidence.json` | Configuration, seed, software versions, check values with limits, formed, merged, present and resolved counts, file digests; schema `dwds/population-evidence/1` |
| `histogram.json` | Common `edges_hz`; for each component the expected source count, count per Hz, constant-rate prediction, catalogue entries, resolved and unresolved counts, and resolved fraction per bin |
| `catalogue_sample.json` | First 50 present-day entries of each component |
| `foreground.json` | Broken power-law `omega` on `frequency_hz` |

| Check | Limit | Meaning |
| --- | --- | --- |
| Histogram weight closure | 1e-12 relative | Bins, underflow and overflow add up to the catalogue weight |
| Formation closure | 1e-12 relative | Formed weight = merged weight + present-day weight |
| Resolved partition | 1e-12 relative | Resolved and unresolved counts add up in every bin |
| Foreground formula | 1e-12 relative | The spectrum equals its direct algebraic form |
| Constant-rate counts | 5 standard errors | Weighted counts per bin equal the analytic expectation for a constant birth rate; bins with fewer than 25 expected entries are only reported |

Repeated runs in the same environment give identical files. Other library or CPU versions can change the last digits, so compare values with tolerances and digests only within one environment.

The two closure checks and the constant-rate check separate formation from the present day: systems that have merged appear in the formation weight and never in the histogram.

## Supported interfaces

| Interface | Input | Output |
| --- | --- | --- |
| `dwds.catalogues.present_day_catalogue` | `FormedBinary` entries with source-frame rates, formation duration in yr, G Msun/c^3 in s, steps | `PresentBinary` entries with expected numbers; `to_document` and `from_document` give JSON, schema `dwds/present-day-catalogue/1` |
| `population.PopulationEntry`, `total_weight` | Identifier, orbital frequency in Hz, multiplicity | Validated entry; compensated total |
| `frequency_bins.observed_frequency_counts` | Pairs of observed GW frequency in Hz and multiplicity; bin edges | Counts per bin, underflow and overflow; `densities_per_hz` |
| `foreground.broken_power_omega` | Frequency and reference in Hz, two amplitudes, two slopes | Omega |

**Counts are not strain.** A histogram gives an expected number of sources, and a density gives sources per Hz. Neither contains amplitude, distance or detector response, so neither may be plotted or used as a strain spectrum.

Catalogue entries hold the orbital frequency. Convert it to the observed GW frequency, 2 f_orb/(1+z), before binning. Bins are half-open, except that the last edge is included. Entries are weighted: 40,000 entries represent many more systems, and statistical errors follow from the weights, not from the total count.

For a LISA foreground, pass `broken_power_omega` to `gw_cosmology.spectra.omega_to_strain_psd` and project the result with LISA-Cosmology. The sky is then assumed isotropic, which is not true for the Galaxy.

## Qualification status and blockers

The evidence level is **numerical fixture**. All systems have one chirp mass and one birth frequency, evolve only through leading-order gravitational-wave emission and form at a constant rate. Weights, rates and the redshift of the extragalactic shell are arbitrary. The resolved state follows a simple rule: fewer than one expected source per 1/T frequency element. It is not an SNR or a detection study. All content is generated under GPL-3.0-only; no external data are used.

| Open item | Consequence for notebooks |
| --- | --- |
| DWD-01, catalogue contract | Sky position, distance and published population catalogues are not part of the package schema |
| DWD-02.1, DWD-02.2, formation and evolution | Gravitational radiation and a constant formation rate only; no star formation history, mass transfer or tides |
| DWD-03.1, DWD-03.2, foregrounds | No foreground is computed from a population |
| DWD-04.1, LISA adapter | No orbital modulation, TDI projection or SNR |
| DWD-05.2, completeness | The resolved fraction is a fixture rule, not a survey completeness |
