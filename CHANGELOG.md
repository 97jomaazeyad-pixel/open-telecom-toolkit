# Changelog

All notable changes to this project are documented here.

## Unreleased

- Added five technical validation reports covering FSPL, link budget, Hata/COST-231, hexagonal cell-count estimation, and coverage-dashboard integration.
- Added reference and invalid-input regression tests for FSPL, link budget, propagation-model limits, radius inversion, and hexagonal cell counts.
- Added finite-number validation to link-budget and coverage calculations.
- Added environment-aware Okumura-Hata radius inversion and exposed urban, suburban, and open-area choices in the dashboard.
- Clarified that idealized hexagonal cell count is not a physical base-station site count.

## 0.1.0a1 (Alpha) — 2026-12-18

- Added FSPL and simplified received-power/link-margin calculations.
- Added Okumura–Hata and COST-231 Hata path-loss estimates with conventional input-range checks.
- Added numerical Hata-family radius inversion and idealized hexagonal cell-count estimates.
- Added a Streamlit dashboard, reproducible quickstart example, and automated regression tests.
- Added Python packaging metadata, contributor/security/citation guidance, issue and pull-request templates, and GitHub Actions CI.
- Added explicit model assumptions and engineering limitations to the documentation.

This is an early educational release. Results have not been calibrated against local drive-test data and are not suitable as a substitute for a professional RF planning study.
