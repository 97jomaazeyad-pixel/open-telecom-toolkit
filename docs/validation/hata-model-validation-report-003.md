# Technical Validation Report #003 — Okumura–Hata and COST-231 Hata

**Project:** Open Telecom Network Toolkit  
**Prepared by:** Zeyad (project maintainer)  
**Report date:** 21 December 2026  
**Validation type:** Equation review, boundary-condition review, and automated regression tests  
**Status:** Equations reviewed against published model descriptions; latest CI result pending.

## 1. Objective and scope

This report checks the path-loss calculations implemented by:

- `hata_path_loss_db(...)`
- `cost231_hata_path_loss_db(...)`

Both functions are in `src/telecom_toolkit/propagation.py`. This is a mathematical and software validation. It does not compare the predictions with local drive-test data or prove accuracy for a particular city.

## 2. Okumura–Hata implementation

The implemented urban baseline is:

\[
L_{urban}=69.55+26.16\log_{10}(f)-13.82\log_{10}(h_b)-a(h_m)
+(44.9-6.55\log_{10}(h_b))\log_{10}(d)
\]

with:

\[
a(h_m)=(1.1\log_{10}(f)-0.7)h_m-(1.56\log_{10}(f)-0.8)
\]

Units are:

- \(f\): MHz
- \(h_b\): metres
- \(h_m\): metres
- \(d\): kilometres
- \(L\): dB

The implemented environment corrections are:

\[
L_{suburban}=L_{urban}-2[\log_{10}(f/28)]^2-5.4
\]

\[
L_{open}=L_{urban}-4.78[\log_{10}(f)]^2
+18.33\log_{10}(f)-40.94
\]

The implemented correction factor \(a(h_m)\) is the medium/small-city version. The project's `city="urban"` option therefore represents that version; the separate dense/large-city mobile-height correction is not currently exposed. This is explicitly documented in `docs/model-assumptions.md`.

The conventional ranges enforced by the implementation are:

| Parameter | Accepted range |
|---|---:|
| Frequency | 150–1500 MHz |
| Distance | 1–20 km |
| Base-station antenna height | 30–200 m |
| Mobile antenna height | 1–10 m |

These ranges and the corresponding Hata equations are consistent with the Altair WinProp documentation.

## 3. COST-231 Hata implementation

The project implements:

\[
L_{COST}=46.3+33.9\log_{10}(f)-13.82\log_{10}(h_b)-a(h_m)
+(44.9-6.55\log_{10}(h_b))\log_{10}(d)+C_m
\]

The correction is:

- \(C_m=0\) dB for a medium-sized city or suburban centre.
- \(C_m=3\) dB for a metropolitan centre.

The code's `metropolitan=True` option adds the 3 dB metropolitan-centre correction. The COST-231 Hata form documented by ETSI TR 143 030 uses the medium/small-city mobile-height correction together with the \(C_m\) term; the implementation follows that form.

The conventional ranges enforced by the implementation are:

| Parameter | Accepted range |
|---|---:|
| Frequency | 1500–2000 MHz |
| Distance | 1–20 km |
| Base-station antenna height | 30–200 m |
| Mobile antenna height | 1–10 m |

## 4. Numerical reference cases

The following values were independently recalculated from the published equations using base-10 logarithms, then compared with the code's documented reference tests.

### 4.1 Okumura–Hata

Inputs: distance = 5 km, frequency = 900 MHz, base-station height = 50 m, mobile height = 1.5 m.

| Environment | Calculated path loss |
|---|---:|
| Urban (medium/small-city correction) | 146.94277 dB |
| Suburban | 137.00017 dB |
| Open area | 118.43636 dB |

The suburban and open-area corrections reduce the calculated loss relative to the urban baseline for this reference case.

### 4.2 COST-231 Hata

Inputs: distance = 5 km, frequency = 1800 MHz, base-station height = 50 m, mobile height = 1.5 m.

| Centre correction | Calculated path loss |
|---|---:|
| Medium-sized city / suburban centre, \(C_m=0\) | 156.73644 dB |
| Metropolitan centre, \(C_m=3\) | 159.73644 dB |

The difference is exactly 3 dB because the metropolitan option changes only \(C_m\) in this model implementation.

### 4.3 Boundary reference cases

The accepted lower and upper corners of each model's conventional input range were also calculated:

| Model | Distance | Frequency | BS height | MS height | Calculated loss |
|---|---:|---:|---:|---:|---:|
| Hata | 1 km | 150 MHz | 30 m | 1 m | 106.96373 dB |
| Hata | 20 km | 1500 MHz | 200 m | 10 m | 135.86146 dB |
| COST-231 Hata | 1 km | 1500 MHz | 30 m | 1 m | 134.91668 dB |
| COST-231 Hata | 20 km | 2000 MHz | 200 m | 10 m | 140.25041 dB |

All values are rounded to five decimal places for reporting.

## 5. Automated tests added

The test suite in `tests/test_toolkit.py` has been extended to include:

- Two lower/upper boundary reference cases for Okumura–Hata.
- Two lower/upper boundary reference cases for COST-231 Hata.
- Eight out-of-range cases for Okumura–Hata, covering both sides of each of its four parameter limits.
- Eight out-of-range cases for COST-231 Hata, covering both sides of each of its four parameter limits.
- A check that an unsupported city label is rejected.

The project already had numerical reference checks for urban, suburban, and open-area Hata calculations, a COST-231 reference check, and a test confirming the 3 dB metropolitan-centre increment. Existing radius-inversion tests also check that the Hata-family inverse returns the original 5 km distance for a constructed reference target.

The expanded suite has 68 collected test cases after parameter expansion, counting each parameterized input as a separate case. The remote GitHub Actions run must be checked separately before claiming all tests pass.

## 6. Engineering limitations

These empirical formulas are useful for preliminary macro-cell estimates within their conventional parameter ranges, but they do not model every feature of an actual radio path.

The model documentation notes that the terrain profile between transmitter and receiver is not considered. Hills, detailed clutter, local reflection, shadowing, diffraction, building penetration, antenna patterns, sectorization, and interference are not fully represented by these basic formulas. The Hata model should not be treated as a substitute for a terrain-aware prediction or local measurement campaign.

The result is a path-loss estimate, not received power, cell-edge throughput, SINR, coverage probability, or network availability. Those require additional link-budget and system parameters.

## 7. Conclusion

The inspected Hata and COST-231 Hata equations, correction terms, and input ranges match the cited model descriptions for the variants implemented by the project. The existing numerical reference values are consistent with independent recalculation from those equations, and additional boundary and rejection cases have been encoded as regression tests.

The project does not currently expose the distinct dense/large-city Hata mobile-height correction. The `urban` option is specifically the medium/small-city baseline, as recorded in the model assumptions. No field-validation claim is made.

## References

1. Altair WinProp, **Hata-Okumura Model**, formulas, conventional parameter ranges, environmental corrections, and model limitations: https://help.altair.com/winprop/topics/winprop/user_guide/propagation_methods/propgation_models_terrain_hata_okmura_model.htm
2. Altair WinProp, **Okumura-Hata Propagation Model**, including medium/small-city and large-city mobile-height corrections and conventional ranges: https://2021.help.altair.com/2021.1/winprop/topics/winprop/user_guide/proman/propagation_models/proman_prop_model_hata.htm
3. ETSI, **TR 143 030 V16.0.0 (2020-09), Annex B — Propagation loss formulas for mobile radiocommunications**, Hata and COST 231-Hata formulas and applicability ranges: https://www.etsi.org/deliver/etsi_tr/143000_143099/143030/16.00.00_60/tr_143030v160000p.pdf
4. Project implementation: [`src/telecom_toolkit/propagation.py`](../../src/telecom_toolkit/propagation.py)
5. Project tests: [`tests/test_toolkit.py`](../../tests/test_toolkit.py)
6. Project model assumptions: [`docs/model-assumptions.md`](../model-assumptions.md)
