---
name: dwds-domain-development
description: Develop and qualify DWDs interfaces and domain functionality.
---

# Domain development

Detector-independent Galactic and extragalactic double white dwarf population models, with optional LISA observation adapters.

Read SPECIFICATIONS.md and ARCHITECTURE.md. Identify the interface and fixture affected by the task, implement the smallest complete change, test valid inputs and invalid boundaries, then document numerical or resource evidence when relevant. Run the repository checks in AGENTS.md.

## Domain workflow

Own detector-independent double white dwarf populations, orbital evolution and emitted foregrounds. LISA response is optional through an adapter; classical inference is not part of this package.

Use the implementation checkpoint in TODO.md and its acceptance evidence in DEV_PLAN.md. Establish a minimal independent fixture, then implement the selected capability. For computational changes, measure precision, memory and runtime on representative inputs. Keep documentation and test status synchronized.
