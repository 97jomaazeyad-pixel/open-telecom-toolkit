# Technical Validation Report #001 — Free-Space Path Loss (FSPL)

**Project:** Open Telecom Network Toolkit  
**Prepared by:** Zeyad (project maintainer)  
**Report date:** 21 December 2026  
**Validation type:** Mathematical and source-code review  
**Status:** Passed for the tested reference cases; field performance was not evaluated.

## 1. Objective and scope

This report checks whether the project's `fspl_db` function calculates free-space basic transmission loss correctly for distance in kilometres and frequency in megahertz.

The implementation reviewed is:

- `src/telecom_toolkit/propagation.py`
- Function: `fspl_db(distance_km, freq_mhz)`

The review compares the implementation with the free-space formulation in **ITU-R Recommendation P.525-5 (11/2024)**. It is a mathematical/code-level check, not a field trial or a validation against drive-test measurements.

## 2. Reference equation

The implementation uses:

\[
L_{FS}(\mathrm{dB}) = 32.44 + 20\log_{10}(d_{km}) + 20\log_{10}(f_{MHz})
\]

where:

- \(d_{km}\) is the transmitter–receiver separation in kilometres.
- \(f_{MHz}\) is the radio frequency in megahertz.
- \(L_{FS}\) is free-space basic transmission loss in decibels.

The underlying Friis free-space relation for isotropic antennas can be written as a linear power-loss ratio:

\[
L_{FS,linear} = \left(\frac{4\pi d}{\lambda}\right)^2
\]

Taking the ratio into decibels gives:

\[
L_{FS}(\mathrm{dB}) = 10\log_{10}(L_{FS,linear})
= 20\log_{10}\left(\frac{4\pi d f}{c}\right)
\]

Here, distance and wavelength must use the same unit, and \(c = 299,792,458\ \mathrm{m/s}\). Converting distance to kilometres and frequency to megahertz gives the constant:

\[
K = 20\log_{10}\left(\frac{4\pi\times10^9}{c}\right)
\approx 32.4478\ \mathrm{dB}
\]

The project uses **32.44**, which is 0.0078 dB below this more precise value. ITU-R P.525-5, Equation (6), publishes the convenient-unit form with the coefficient rounded to **32.4**. The project's two-decimal coefficient is therefore a closer decimal approximation to the exact conversion constant; it should not be described as the exact coefficient printed in the Recommendation.

## 3. Reference calculations

| Distance | Frequency | Project output (dB) | Using K = 32.4478 dB (dB) | Difference |
|---:|---:|---:|---:|---:|
| 1 km | 900 MHz | 91.52 | 91.5326 | -0.0078 dB |
| 1 km | 1800 MHz | 97.55 | 97.5532 | -0.0078 dB |
| 5 km | 900 MHz | 105.50 | 105.5120 | -0.0078 dB |
| 0.5 km | 900 MHz | 85.50 | 85.5120 | -0.0078 dB |

For the four reference cases above, the implementation agrees with the equation using its configured coefficient of 32.44. The difference from the more precise coefficient is constant because it comes only from the constant term; the distance and frequency terms are unchanged.

The values in the project-output column are rounded to two decimal places. Small differences between subtracting displayed table values and subtracting unrounded values are therefore expected.

## 4. Interpretation of the results

### 4.1 Doubling frequency

At a fixed distance, doubling frequency changes free-space loss by:

\[
20\log_{10}(2) = 6.0206\ \mathrm{dB}
\]

This follows directly from the frequency term in the equation. In the rounded table, the displayed change is 97.55 − 91.52 = 6.03 dB; the 0.01 dB difference from 6.0206 dB is caused by rounding the two displayed values.

### 4.2 Increasing distance by a factor of five

At a fixed frequency, increasing distance from 1 km to 5 km changes free-space loss by:

\[
20\log_{10}(5) = 13.9794\ \mathrm{dB}
\]

The rounded table shows 105.50 − 91.52 = 13.98 dB, consistent with the theoretical change.

Doubling distance similarly increases free-space loss by 6.0206 dB.

### 4.3 Free space versus a real radio path

FSPL represents ideal free-space spreading and does not itself model building or terrain blockage, diffraction, clutter, wall penetration, atmospheric-gas absorption, rain attenuation, or multipath fading. The relevance and magnitude of these effects depend on frequency, path length, geometry, and environment.

Multipath should not be described as an extra loss in every case: reflected components can combine constructively or destructively at the receiver, producing local signal enhancement or fading. Likewise, rain and atmospheric attenuation are frequency- and path-dependent and should not be treated as a material correction for every cellular-frequency link.

A log-distance model with path-loss exponent \(n\) changes by \(10n\) dB per tenfold increase in distance. Thus, the illustrative range \(n=3\) to \(n=4\) corresponds to 30–40 dB per decade; this is an example, not a universal value for all urban sites.

FSPL is a useful ideal reference and is often a lower-loss reference for ordinary terrestrial planning. It is not a strict universal lower bound for every possible propagation condition; specialized propagation modes such as ducting can produce path losses below free-space loss.

## 5. Engineering applicability and limitations

FSPL is appropriate as a baseline calculation when the free-space assumptions are a reasonable approximation, such as an unobstructed point-to-point link with adequate Fresnel-zone clearance and operation in the far field. The far-field condition depends on antenna geometry as well as wavelength; simply stating that distance is greater than one wavelength is not a complete antenna far-field test.

FSPL alone is not a sufficient coverage model for urban cellular networks, indoor coverage, or obstructed/non-line-of-sight paths. It also does not include practical antenna gains, feeder losses, polarization mismatch, or implementation losses. Those terms belong in a complete link budget.

For preliminary cellular coverage work, use the project's Okumura–Hata or COST-231 Hata models within their stated applicability ranges, and include an appropriate fade margin and other link-budget terms. Final planning should be checked against local conditions and, where needed, measurements.

## 6. Source-code and automated-test review

The current implementation is in `src/telecom_toolkit/propagation.py`. It converts the inputs to floating-point values and rejects non-finite or non-positive distance and frequency values through the `_positive` helper. Therefore, a statement that the current function accepts zero or negative inputs would be incorrect for the reviewed source version.

The current test file, `tests/test_toolkit.py`, includes:

- A numerical FSPL reference assertion for 1 km at 900 MHz, with a 0.02 dB tolerance.
- A check that zero distance raises `ValueError`.

The other three values in Section 3 are documented calculation examples; they are not all separate FSPL assertions in the current automated test suite. A useful follow-up is to parameterize the four reference cases as regression tests with an explicit tolerance, and to add cases for zero, negative, infinity, and NaN inputs.

No claim is made here about ten additional test cases because their exact input/output records and a reproducible test artifact were not included with the submitted report.

## 7. Conclusion

For the four reference cases in this report, the project's FSPL implementation is mathematically consistent with the free-space equation using its configured coefficient of 32.44. The 0.0078 dB offset from the more precise coefficient is a fixed coefficient-rounding difference, not a distance- or frequency-dependent error.

This conclusion is limited to the formula and the tested reference values. It does not establish field accuracy or validate a complete RF coverage prediction.

## References

1. ITU-R, **Recommendation P.525-5 (11/2024), Calculation of free-space attenuation**, especially Equations (5) and (6): https://www.itu.int/rec/R-REC-P.525-5-202411-I/en
2. Project implementation: [`src/telecom_toolkit/propagation.py`](../../src/telecom_toolkit/propagation.py)
3. Project tests: [`tests/test_toolkit.py`](../../tests/test_toolkit.py)
