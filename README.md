# Open Telecom Network Toolkit

[![Tests](https://github.com/97jomaazeyad-pixel/open-telecom-toolkit/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/97jomaazeyad-pixel/open-telecom-toolkit/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An open-source Python toolkit for introductory radio-frequency (RF) planning and link analysis. **Project status: Alpha** — APIs and calculations may evolve as independent reference cases and user feedback are added.

## Features

- Free-space path loss (FSPL).
- Received power and link margin calculations.
- Okumura–Hata path loss with urban, suburban, and open-area corrections.
- COST-231 Hata path loss with optional metropolitan-centre correction.
- Hata-family cell-radius estimation by numerical inversion.
- Idealized hexagonal cell-count estimate.
- Streamlit dashboard and automated pytest checks.

> **Engineering disclaimer:** This toolkit is intended for education and preliminary estimates. Empirical propagation models do not replace a calibrated propagation study, terrain/clutter analysis, antenna-pattern and interference analysis, or drive testing.

## Requirements and installation

- Python 3.10 or newer.
- Install from the repository root:

```powershell
py -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dashboard,test]"
```

## Run the dashboard

```powershell
streamlit run app/dashboard.py
```

Open the local URL printed by Streamlit (normally `http://localhost:8501`).

## Run tests

```powershell
python -m pytest -v
```

## Model applicability and assumptions

The implementation enforces conventional empirical-model ranges:

| Model | Frequency | Distance | Base-station height | Mobile height |
|---|---:|---:|---:|---:|
| Okumura–Hata | 150–1500 MHz | 1–20 km | 30–200 m | 1–10 m |
| COST-231 Hata | 1500–2000 MHz | 1–20 km | 30–200 m | 1–10 m |

These are conventional model applicability limits, not guarantees of prediction accuracy in a particular environment. The COST-231 metropolitan-centre correction adds 3 dB when enabled. Cell radius is obtained by numerically inverting the model's distance term and is returned only when the requested path loss maps to a radius between 1 and 20 km. Cell count assumes ideal hexagonal cells; real radio planning must account for overlap, terrain, clutter, antenna patterns, traffic, and interference.

The formulas and applicability limits are documented in the [Altair WinProp Okumura–Hata reference](https://help.altair.com/winprop/topics/winprop/user_guide/proman/propagation_models/proman_prop_model_hata.htm) and the [Altair Hata–Okumura / COST-Hata reference](https://help.altair.com/winprop/topics/winprop/user_guide/propagation_methods/propgation_models_terrain_hata_okmura_model.htm). Implementations should be checked against measured local conditions before any engineering deployment.

## Project layout

- `src/telecom_toolkit/`: calculation library
- `app/dashboard.py`: Streamlit interface
- `tests/`: automated regression tests
- `examples/quickstart.py`: reproducible end-to-end examples
- `docs/model-assumptions.md`: formulas, units, model limits, and engineering caveats
- `docs/validation/`: technical validation reports
- `CHANGELOG.md`: alpha release notes and version history
- `.github/workflows/tests.yml`: CI on Python 3.10–3.12

## Worked examples and model notes

Run `python examples/quickstart.py` after installing the package to print reproducible FSPL, link-budget, Hata, COST-231, and cell-count examples. See [model assumptions](docs/model-assumptions.md) for equations, units, and limitations.

The project's numerical validation records are available here:

- [Technical Validation Report #001 — FSPL](docs/validation/fspl-validation-report-001.md)
- [Technical Validation Report #002 — Link Budget](docs/validation/link-budget-validation-report-002.md)
- [Technical Validation Report #003 — Okumura–Hata and COST-231 Hata](docs/validation/hata-model-validation-report-003.md)
- [Technical Validation Report #004 — Cell Radius and Hexagonal Cell Count](docs/validation/coverage-and-hexagon-validation-report-004.md)
- [Technical Validation Report #005 — Coverage Dashboard and Hata Environment Selection](docs/validation/coverage-dashboard-validation-report-005.md)

## Contributing and security

Read `CONTRIBUTING.md` before opening a pull request. See `MAINTAINERS.md` for ownership and support expectations. Please report vulnerabilities privately as described in `SECURITY.md`; do not publish credentials or sensitive details in public issues.

## Citation

See `CITATION.cff` for citation metadata.

## License

MIT. See `LICENSE`.
