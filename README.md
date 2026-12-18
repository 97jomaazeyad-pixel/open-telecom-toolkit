# Open Telecom Network Toolkit

An open-source Python toolkit for introductory radio-frequency (RF) planning and link analysis.

The project currently provides:
- Free-space path loss (FSPL).
- Received power and link margin calculations.
- Okumura–Hata propagation loss with urban, suburban, and open-area corrections.
- COST-231 Hata propagation loss with optional metropolitan correction.
- Hata-family cell-radius estimation by numerical inversion.
- An idealized hexagonal cell-count estimate.
- A Streamlit dashboard and pytest tests.

> **Engineering disclaimer:** This toolkit is intended for education and preliminary estimates. Empirical propagation models do not replace a calibrated propagation study, terrain/clutter analysis, antenna-pattern and interference analysis, or drive testing.

## Requirements

- Python 3.10 or newer
- Dependencies listed in `requirements.txt`

## Run on Windows (PowerShell)

From the repository root:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:PYTHONPATH = "src"
streamlit run app/dashboard.py
```

Open the local URL printed by Streamlit (normally `http://localhost:8501`).

## Run tests

```powershell
$env:PYTHONPATH = "src"
pytest -v
```

## Model applicability and assumptions

The implementation enforces conventional empirical-model ranges:

| Model | Frequency | Distance | Base-station height | Mobile height |
|---|---:|---:|---:|---:|
| Okumura–Hata | 150–1500 MHz | 1–20 km | 30–200 m | 1–10 m |
| COST-231 Hata | 1500–2000 MHz | 1–20 km | 30–200 m | 1–10 m |

These are conventional model applicability limits, not guarantees of prediction accuracy in a particular environment. The COST-231 metropolitan correction adds 3 dB when enabled. Cell radius is obtained by inverting the model's distance term and is returned only when the requested path loss maps to a radius between 1 and 20 km. Cell count assumes ideal hexagonal cells; real radio planning must account for overlap, terrain, clutter, antenna patterns, traffic, and interference.

## Project layout

- `src/telecom_toolkit/`: calculation library
- `app/dashboard.py`: Streamlit interface
- `tests/`: automated tests

## License

MIT. See [LICENSE](LICENSE).
