# Contributing

Thank you for considering a contribution to Open Telecom Network Toolkit. The project is in an early educational stage; focused bug reports, independently checked examples, documentation improvements, and small tested changes are especially useful.

## Before you start

1. Search existing issues to avoid duplicating work.
2. For a substantial change, open an issue describing the engineering problem and the proposed approach before submitting a pull request.
3. Do not present empirical estimates as measured network performance. Include units, assumptions, and the intended model applicability range.

## Development setup

Python 3.10 or newer is recommended.

```powershell
py -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install -e ".[dashboard,test]"
$env:PYTHONPATH = "src"
pytest -v
```

Run the dashboard with:

```powershell
streamlit run app/dashboard.py
```

## Pull request expectations

- Keep changes focused and explain the engineering reason.
- Add or update tests for every calculation change.
- Use SI-derived units stated by the function or UI labels; do not silently change units.
- State the source or derivation for empirical equations and numerical reference values.
- Preserve model validity checks and user-facing limitations.
- Run the full test suite before opening a pull request.
- Do not include virtual environments, caches, credentials, API keys, or personal data.

## Reporting calculation discrepancies

Please include the model, all input values with units, the expected result and its source, the observed result, and whether the difference is rounding or a formula mismatch. Screenshots are welcome, but text values are needed to reproduce a calculation.

By contributing, you agree that your contributions are provided under the repository's MIT license.
