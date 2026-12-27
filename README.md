# DWDs

Detector-independent Galactic and extragalactic double white dwarf population models, with optional LISA observation adapters.

## Scope

Weighted population catalogues, source model descriptions, aggregate foreground spectra and detector-specific projection adapters.

## Development status

`PopulationEntry` validates basic weighted catalogue records; `total_weight` aggregates iterable weights without materializing a new list.

An independent smooth broken-power-law Galactic foreground template complements weighted population counts.

Weighted observed GW frequency counts complement the existing population contracts. The streaming histogram returns explicit out-of-band weights and counts per Hz, without claiming a foreground strain or event rate.

## Technology

Python; optional native kernels. Linux is the target platform. Software releases are distributed through GitHub Releases and applicable Python and Conda package channels.

## Dependencies

| Repository | Integration role |
| --- | --- |
| [GW-Core](https://github.com/guillaumeboileaupro/GW-Core) | Planned required integration dependency |
| [GW-Sources](https://github.com/guillaumeboileaupro/GW-Sources) | Planned required integration dependency |
| [LISA-TDI](https://github.com/guillaumeboileaupro/LISA-TDI) | Optional adapter or integration |

## Development

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

- [Requirements](SPECIFICATIONS.md)
- [Architecture](ARCHITECTURE.md)
- [Development plan](DEV_PLAN.md)
- [Tasks](TODO.md)
- [Validation](docs/VALIDATION.md)
- [User workflows](docs/USER_EXPERIENCE.md)

## Licence

GPL-3.0-only. See [LICENSE](LICENSE).
