# Technical Validation Report #005 — Coverage Dashboard and Hata Environment Selection

**Project:** Open Telecom Network Toolkit  
**Prepared by:** Zeyad (project maintainer)  
**Report date:** 21 December 2026  
**Validation type:** Dashboard source review, API integration review, and automated regression tests  
**Status:** Passed in GitHub Actions on Python 3.10, 3.11, and 3.12; all 96 collected test cases passed in each environment. See [workflow run #54](https://github.com/97jomaazeyad-pixel/open-telecom-toolkit/actions/runs/50786007454).

## 1. Objective and scope

This report records a usability and integration improvement to the Streamlit dashboard in `app/dashboard.py`.

The coverage tab previously used the default urban Okumura–Hata correction only, even though the calculation library supported urban, suburban, and open-area corrections. That meant the dashboard exposed fewer options than the underlying model.

The update exposes the three implemented Okumura–Hata environments and passes the selected environment into the cell-radius inversion function.

## 2. API integration change

The function `cell_radius_km(...)` now accepts an optional `city` argument for the Okumura–Hata model:

- `urban`: the small/medium-city mobile-height correction; this remains the default for backwards compatibility.
- `suburban`: the suburban correction.
- `open`: the open-area correction.

The selected environment is passed consistently when calculating the path-loss interval at 1 km and 20 km and during every bisection iteration. This is important because the forward model and inverse calculation must use the same correction.

For COST-231 Hata, the environment selector is not used. Its separate `metropolitan` flag controls the 3 dB metropolitan-centre correction. Passing a Hata city argument to COST-231 now raises a clear `ValueError`, avoiding an ambiguous combination of model options.

## 3. Dashboard improvements

The dashboard coverage tab now provides:

- A propagation-model selector for Okumura–Hata or COST-231 Hata.
- An environment selector for Okumura–Hata: urban, suburban, or open area.
- A separate metropolitan-centre checkbox for COST-231 Hata.
- Input captions showing the conventional model ranges.
- Result captions clarifying the idealized hexagonal assumption and that estimated cell count is not physical site count.

The link-budget tab now constrains the user-interface input for additional losses to non-negative values and explains the meaning of receiver sensitivity. The API itself continues to accept any finite dB term, because system-specific gain terms may be represented separately by advanced callers.

The FSPL tab also states that its result is ideal free-space loss and excludes real-world propagation effects.

## 4. Reference checks for environment-specific inversion

The new inverse tests use hard-coded reference path losses evaluated independently from the forward function:

| Hata environment | Frequency | BS height | MS height | Reference path loss | Expected radius |
|---|---:|---:|---:|---:|---:|
| Urban | 900 MHz | 50 m | 1.5 m | 146.94277454 dB | 5 km |
| Suburban | 900 MHz | 50 m | 1.5 m | 137.00016729 dB | 5 km |
| Open area | 900 MHz | 50 m | 1.5 m | 118.43635645 dB | 5 km |

These cases check that selecting a different Hata environment changes the target path loss as expected while the inverse still returns the same 5 km distance for that environment's corresponding reference value.

## 5. Automated tests and validation limits

The test suite now contains **96 collected cases after parameter expansion**. The latest five additional cases cover:

- Three environment-specific Hata inverse reference cases.
- Rejection of an unsupported Hata environment label.
- Rejection of a Hata environment argument when COST-231 Hata is selected.

The existing suite also covers FSPL, link-budget calculations, Hata/COST-231 reference values and applicability limits, radius inversion at model boundaries, and ideal hexagonal cell counts.

GitHub Actions compiles the dashboard source and runs the package's quickstart and pytest suite on Python 3.10, 3.11, and 3.12. The workflow does not launch a real browser session or perform a manual visual review of the rendered Streamlit interface. That remains a separate user-interface verification step.

## 6. Conclusion

The dashboard now exposes the Hata environment choices already supported by the calculation library, and the radius inversion applies the selected environment consistently. COST-231's metropolitan-centre option remains separate and explicit.

This change improves consistency between the library and its user interface. It does not make the dashboard a complete RF planning system and does not establish real-world coverage accuracy.

## References

1. Project dashboard: [`app/dashboard.py`](../../app/dashboard.py)
2. Project coverage implementation: [`src/telecom_toolkit/coverage.py`](../../src/telecom_toolkit/coverage.py)
3. Project tests: [`tests/test_toolkit.py`](../../tests/test_toolkit.py)
4. Project model assumptions: [`docs/model-assumptions.md`](../model-assumptions.md)
5. Related mathematical validation: [Technical Validation Report #004 — Cell Radius and Hexagonal Cell Count](coverage-and-hexagon-validation-report-004.md)
