# Technical Validation Report #004 — Cell Radius and Hexagonal Cell Count

**Project:** Open Telecom Network Toolkit  
**Prepared by:** Zeyad (project maintainer)  
**Report date:** 21 December 2026  
**Validation type:** Mathematical review, numerical inversion checks, boundary validation, and automated regression tests  
**Status:** Code changes and tests committed; latest CI result pending.

## 1. Objective and scope

This report reviews two functions in `src/telecom_toolkit/coverage.py`:

- `cell_radius_km(...)`: estimates the distance corresponding to a specified Hata-family path loss.
- `cells_needed(area_km2, radius_km)`: estimates the number of ideal regular-hexagon cells required to cover a target area.

These calculations are preliminary mathematical tools. They do not produce a real site plan, predict irregular radio coverage, or determine the number of physical base-station sites.

## 2. Hata-family radius inversion

For fixed frequency and antenna heights, the implemented Hata-family path-loss equations have the distance-dependent term:

\[
L(d)=A+B\log_{10}(d)
\]

where \(A\) collects terms independent of distance and:

\[
B=44.9-6.55\log_{10}(h_b)
\]

The implementation restricts base-station height to 30–200 m. Over this range, \(B\) is positive, so the model path loss increases monotonically as distance increases. This allows the code to use bisection safely over its supported interval.

The function:

1. Validates the selected model name and finite target path loss.
2. Evaluates the selected Hata-family model at 1 km and 20 km.
3. Rejects a target path loss outside that model-specific interval.
4. Applies bisection for up to 80 iterations, stopping if floating-point precision no longer permits a distinct midpoint.
5. Returns the midpoint as the estimated radius in kilometres.

This is a numerical inverse of the implemented model, not a measured radio-coverage radius. The applicable frequency and antenna-height ranges remain those enforced by the selected propagation function.

## 3. Independent inversion reference cases

The inverse tests use independently evaluated path-loss values rather than generating the target loss by calling the same forward-model function inside the test. This avoids a purely self-referential forward-then-inverse test.

| Model | Input frequency | BS height | MS height | Reference path loss | Expected inverse radius |
|---|---:|---:|---:|---:|---:|
| Okumura–Hata | 900 MHz | 50 m | 1.5 m | 146.94277454 dB | 5 km |
| COST-231 Hata, metropolitan | 1800 MHz | 50 m | 1.5 m | 159.73643572 dB | 5 km |

The test suite also uses independently evaluated loss values at the 1 km and 20 km boundaries for both models. It verifies that inversion returns the corresponding boundary distance to within \(10^{-8}\) km.

## 4. Ideal regular-hexagon area

The area of a regular hexagon with side length \(a\) is:

\[
A_{hex}=\frac{3\sqrt{3}}{2}a^2
\]

For a regular hexagon, the circumradius (centre to vertex) equals its side length. The project therefore uses:

\[
A_{cell}=\frac{3\sqrt{3}}{2}R^2
\]

where \(R\) is the cell's circumradius in kilometres. The inradius (centre to midpoint of a side) is \(\frac{\sqrt{3}}{2}R\); it is not the radius used in this implementation.

This distinction matters: entering an inradius where the function expects a circumradius changes the estimated cell area and count.

## 5. Cell-count calculation and examples

The implementation calculates:

\[
N=\left\lceil\frac{A_{target}}{A_{cell}}\right\rceil
=\left\lceil\frac{A_{target}}{(3\sqrt{3}/2)R^2}\right\rceil
\]

The result is rounded upward so that the aggregate ideal hexagonal area is not less than the target area.

| Target area | Cell circumradius | Ideal area per cell | Estimated cells |
|---:|---:|---:|---:|
| 100 km² | 1 km | 2.59808 km² | 39 |
| 100 km² | 2 km | 10.39230 km² | 10 |
| 1 km² | 10 km | 259.80762 km² | 1 |

These examples validate the implemented geometry and rounding rule. They do not include overlap, boundary inefficiency, roads, water, terrain, clutter, traffic, capacity, sectorization, or interference.

## 6. Code hardening

The coverage implementation has been updated to:

- Reject non-string or unsupported model identifiers with a clear `ValueError`.
- Reject non-finite target path-loss values before attempting inversion.
- Keep the bisection interval within 1–20 km and stop if floating-point precision prevents a new midpoint.
- Reject non-finite or non-positive target areas and radii.
- Detect an underflowed cell-area calculation and an unrepresentable required cell count rather than returning a misleading value.
- Return at least one cell for any positive target area and representable cell area.
- Document explicitly that the supplied radius is the hexagon circumradius.

The radius inversion continues to rely on the Hata-family functions to validate frequency, base-station height, and mobile-station height.

## 7. Automated regression coverage

The test suite now includes:

- Independent Hata and COST-231 Hata inverse reference cases at 5 km.
- Independent inversion checks at the 1 km and 20 km model boundaries for both propagation models.
- Rejection of NaN and positive/negative infinity as target path-loss values.
- Rejection of unsupported model identifiers, including a non-string value.
- Three expected cell-count cases to check the hexagonal-area formula and upward rounding.
- Eight invalid-area/radius cases, covering zero, negative, infinity, and NaN inputs.

Together with the previously documented FSPL, link-budget, Hata, and COST-231 cases, the suite contains **91 collected cases after parameter expansion**. The latest GitHub Actions run must complete successfully before treating this latest set as CI-verified.

## 8. Engineering interpretation and limitations

A regular hexagonal tiling is a convenient idealization for planning and simulation. Real radio cells are not perfect hexagons: their effective boundaries depend on propagation, antenna patterns, terrain, clutter, interference, load, handover strategy, and the chosen signal-quality threshold.

The function returns a number of idealized cells, not a number of base-station sites. A physical site may contain multiple sectors. For example, 3GPP TR 36.942 describes a macro-cell simulation layout with three sectors per site on a hexagonal grid and an inter-site distance of 3R. That system layout should not be confused with this project's simple area-divided-by-hexagon-area calculation.

A production network design needs a site/sector layout, capacity and traffic assumptions, coverage and interference simulation, and validation against local measurements.

## 9. Conclusion

The radius inversion uses a monotonic Hata-family distance relationship over the enforced parameter range and now validates its model name and target path loss explicitly. The hexagonal cell-count formula is mathematically correct when the supplied radius is interpreted as the regular hexagon's circumradius (equal to its side length).

The added reference tests are based on hard-coded independently evaluated path-loss values and explicit geometric expected counts. This supports mathematical and software validation, but it does not establish real-world network coverage or a practical site count.

## References

1. Eric W. Weisstein, **Regular Hexagon**, Wolfram MathWorld. The entry gives the regular-hexagon area formula \(A=\frac{3\sqrt{3}}{2}a^2\) and states that the circumradius equals the side length: https://mathworld.wolfram.com/RegularHexagon.html
2. ETSI / 3GPP, **TR 36.942 V18.0.0 (2024-05), Radio Frequency (RF) system scenarios**, Section 4.4.1.1. The example macro deployment uses three-sector sites on a hexagonal grid and defines inter-site distance as 3R: https://www.etsi.org/deliver/etsi_tr/136900_136999/136942/18.00.00_60/tr_136942v180000p.pdf
3. Project implementation: [`src/telecom_toolkit/coverage.py`](../../src/telecom_toolkit/coverage.py)
4. Project tests: [`tests/test_toolkit.py`](../../tests/test_toolkit.py)
5. Project model assumptions: [`docs/model-assumptions.md`](../model-assumptions.md)
