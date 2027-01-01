# DWDs - Backlog

- [ ] **DWD-01 - Define population catalogue schema**: Specify binary parameters, population weights, reference frames, completeness and provenance.
- [ ] **DWD-02 - Implement population and waveform interfaces**: Develop documented physical distributions and source models, with explicit reproducible sampling.
- [ ] **DWD-03 - Develop aggregate foreground spectra**: Evaluate population normalization, spectral aggregation and uncertainty on controlled populations.
- [ ] **DWD-04 - Implement LISA adapter**: Project detector-independent signals using documented response conventions; keep the population library usable without LISA.
- [ ] **DWD-05 - Validate and benchmark population calculations**: Compare reference calculations, weights, spectra, sampling error and memory scaling.
- [ ] **DWD-06 - Deliver user workflows**: Provide small synthetic catalogues, CLI and notebooks; keep large data external and identified.

## Implementation checkpoints

Complete these checkpoints within their parent tasks; keep the parent open until its acceptance checks are satisfied.

- [x] **DWD-01.1 - Define weighted formation and present-day catalogues**: Distinguish formation rates, extant binaries, source and observed frequencies, white-dwarf types and weights. Validate units and mutually exclusive classification.
- [ ] **DWD-02.1 - Develop population formation and binary-evolution interfaces**: Keep alternative population synthesis models distinct. Record formation history, metallicity, initial mass normalization and delay distributions; test controlled scenarios.
- [ ] **DWD-02.2 - Develop orbital evolution and spectral emission**: Separate detached circular systems from interacting systems. Define Roche-limit, transfer and tidal model domains; test valid limiting cases and termination.
- [ ] **DWD-03.1 - Develop extragalactic foreground integrals**: Integrate weighted populations over redshift, formation history and source spectra; check contributions by class, redshift and model scenario close to the total.
- [ ] **DWD-03.2 - Develop Galactic and directional population spectra**: Separate spatial distribution, intrinsic population spectral output and detector-time modulation; test sky-map normalization and weights.
- [ ] **DWD-05.1 - Validate phenomenological spectrum fits**: Test smooth spectral shape normalization, knee and asymptotic slopes, convergence with sample size, uncertainty and comparisons to independent scientific references.
- [ ] **DWD-05.2 - Provide population sensitivity experiments**: Vary one physical assumption at a time and document effects on spectra and uncertainty; distinguish signal detectability from parameter identifiability.

## Current implementation evidence

- DWD-03.1, DWD-03.2: Weighted observed GW frequency counts complement the existing population contracts. The streaming histogram returns explicit out-of-band weights and counts per Hz, without claiming a foreground strain or event rate. See [validation](docs/VALIDATION.md). Checkpoints remain open for the outstanding acceptance criteria.

## Current spectral research implementation

- An independent smooth broken-power-law Galactic foreground template complements weighted population counts. See [validation](docs/VALIDATION.md). Further acceptance criteria remain open.

## Observation and spectral qualification checkpoints

- [ ] Validate an independently specified one-binary, then small weighted present-day population fixture: orbital vs GW frequency, mass/distance, weights and observing duration. Check bin counts and integrated foreground normalization independently before fitting an unresolved spectral model.
- [ ] Keep a separate LISA-projected observation fixture with qualified TDI response; distinguish resolved catalogue counts from residual foreground power.

## Next integrated scientific milestones (2026-12-29)

- [ ] **DWD-03.3**: On a small weighted detached circular catalogue, derive finite-observation Fourier strain contributions from independently qualified waveforms. Verify integrated mean-square strain, leakage across frequency bins and source-weight normalization separately from counts/Hz. Use disjoint resolved/unresolved masks; preserve coherent cross terms for overlapping sources.
- [ ] **DWD-04.1**: Supply sample sky directions and latent h_plus/h_cross to LISA-Source; require independently qualified broadband LISA-TDI response before claiming seasonal Galactic foreground modulation. Compare monopole and directional segment covariance, and retain separate intrinsic and projected spectra.

## Native-first architecture correction

- [ ] **Native production gate**: Implement population and frequency-bin reductions in Rust, with optional C++/GPU for validated heavy numerical work; retain Python catalog ingestion and plotting interfaces, independent Galactic/extragalactic fixtures. Record owned native API, shared data schema, independent scientific parity, Linux build, parallel CPU and bounded-memory measurements. Qualify CUDA/ROCm and distributed execution by workload; do not close this gate on documentation or Python-only tests.
- [ ] **Constants and configuration gate**: Audit all physical literals and consume versioned GW-Constants where applicable; retain explicit configuration, reference fixtures and historical parameter sets; test unit and binary64 parity.
