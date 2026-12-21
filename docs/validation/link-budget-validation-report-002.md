# Technical Validation Report #002 — Link Budget

**Project:** Open Telecom Network Toolkit  
**Prepared by:** Zeyad (project maintainer)  
**Report date:** 21 December 2026  
**Validation type:** Mathematical, source-code, and automated regression review  
**Status:** Reference cases encoded as tests; continuous-integration result pending.

## 1. Objective and scope

This report validates the project's simplified link-budget calculations:

- `received_power_dbm(...)`
- `link_margin_db(...)`

The implementation is in `src/telecom_toolkit/link_budget.py`. The received-power calculation uses the project's FSPL function and one lumped additional-loss term. It is therefore an educational baseline, not a complete radio-system budget.

## 2. Equations and units

The received-power equation implemented by the project is:

\[
P_{RX}(\mathrm{dBm}) =
P_{TX}(\mathrm{dBm}) + G_{TX}(\mathrm{dBi}) + G_{RX}(\mathrm{dBi})
- L_{FS}(\mathrm{dB}) - L_{other}(\mathrm{dB})
\]

where:

- \(P_{TX}\) is transmitter output power in dBm.
- \(G_{TX}\) and \(G_{RX}\) are transmitter and receiver antenna gains in dBi.
- \(L_{FS}\) is free-space path loss in dB, calculated using the project's FSPL function.
- \(L_{other}\) is the combined additional loss entered as `other_losses_db`, in dB.
- \(P_{RX}\) is the estimated received power in dBm.

The implementation calculates link margin as:

\[
M(\mathrm{dB}) = P_{RX}(\mathrm{dBm}) - P_{sens}(\mathrm{dBm})
\]

where \(P_{sens}\) is the receiver sensitivity supplied by the caller. A positive margin means the estimated received power is above the stated sensitivity threshold; a negative margin means it is below that threshold.

These additions and subtractions are appropriate because the power quantities are expressed logarithmically. The general link-budget form is transmitted power plus gains minus losses. See the NASA link-budget overview and the ITU-hosted link-budget calculation material in the references.

## 3. Reference calculations

The following examples use the project's FSPL coefficient (32.44) and the two equations above. Values in the result columns are rounded to two decimal places.

| Case | Tx power (dBm) | Tx gain (dBi) | Rx gain (dBi) | Distance | Frequency | Other losses (dB) | Rx power (dBm) | Sensitivity (dBm) | Margin (dB) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 30 | 15 | 0 | 1 km | 900 MHz | 2 | -48.52 | -100 | 51.48 |
| 2 | 20 | 2 | 3 | 0.5 km | 1800 MHz | 1.5 | -68.02 | -90 | 21.98 |
| 3 | 43 | 18 | 2 | 5 km | 900 MHz | 3 | -45.50 | -95 | 49.50 |
| 4 | 10 | 0 | 0 | 1 km | 900 MHz | 0 | -81.52 | -100 | 18.48 |

Example for Case 1:

\[
P_{RX} = 30 + 15 + 0 - 91.52485 - 2
\approx -48.52\ \mathrm{dBm}
\]

\[
M = -48.52485 - (-100) \approx 51.48\ \mathrm{dB}
\]

The same arithmetic is applied to the other cases. These are reproducible numerical examples, not measurements from a physical RF link.

## 4. Source-code review and hardening

The review confirmed that the original implementation used the intended signed arithmetic but converted link-budget inputs directly to floating point without checking for non-finite values. That allowed `NaN` or infinity in power, gain, or additional-loss inputs to propagate into the result.

The implementation has now been hardened with a shared finite-number check for:

- Transmitter power.
- Transmitter antenna gain.
- Receiver antenna gain.
- Additional link losses.
- Received power and receiver sensitivity used to calculate margin.

Invalid non-finite values now raise `ValueError`. Distance and frequency continue to be validated by the FSPL function.

This validation does not force antenna gains or power values to be positive: negative dBm power levels and negative dBi gains can be physically meaningful. The function also does not infer or calculate receiver sensitivity; it must be supplied by the caller.

## 5. Automated regression coverage

The test suite now includes four parameterized link-budget reference cases. Each case checks both received power and link margin to an absolute tolerance of 0.01 dB.

Additional parameterized tests verify that `received_power_dbm` rejects positive infinity, negative infinity, and NaN for each of its four non-path inputs, and that `link_margin_db` rejects those values for both of its inputs.

The test suite contains 50 collected test cases after parameter expansion, including the existing propagation and coverage tests. The CI workflow result must be checked separately; the addition of tests alone is not evidence that a remote CI run has passed.

## 6. Engineering limitations

This implementation is deliberately simplified:

- It uses free-space path loss only. Real paths may require a terrain- and environment-appropriate propagation model.
- `other_losses_db` combines miscellaneous losses into one input. The function does not separately model transmitter feeder loss, receiver feeder loss, connector loss, polarization mismatch, body loss, building penetration, diffraction, or fading.
- It assumes the supplied antenna gains are relevant in the direction of the link. Antenna pattern, alignment, polarization, and installation effects are not evaluated.
- It accepts receiver sensitivity as an input. Sensitivity depends on receiver characteristics and operating conditions such as bandwidth, noise figure, modulation/coding, and required error performance; this function does not derive it.
- It does not compute thermal noise, interference, SINR, throughput, availability, fade margin, or link reliability.
- It does not establish that a real link will work. A positive calculated margin is meaningful only to the extent that the supplied assumptions and sensitivity threshold represent the actual system.

For preliminary studies, this function is useful as an arithmetic building block. A deployment-grade budget should itemize the losses and gains, use an appropriate propagation model, and account for the system's receiver and availability requirements.

## 7. Conclusion

The code follows the intended simplified link-budget equations. Four reference scenarios are now encoded as automated tests, and finite-input validation has been added to prevent invalid numeric values from silently contaminating results.

This is a software and arithmetic validation only. It is not a field validation, a complete RF design review, or a guarantee of link availability.

## References

1. NASA, **App Development Challenge — Appendix D: Link Budget**, which introduces the link budget as received power equal to transmitted power plus gains minus losses: https://www.nasa.gov/wp-content/uploads/2024/08/fy25-adc-handbook.pdf
2. International Telecommunication Union, **Link budget calculation** (ITU-hosted training material), including the received-power expression with transmitter/receiver gains and path/system losses: https://www.itu.int/en/ITU-D/Regional-Presence/Africa/Documents/Capacity%20building%20workshop%20on%20SMS4DC/Second%20week%20presentations.pdf
3. NTIA, **Communications Receiver Performance Degradation Handbook**, Section 2.3.2, Link Budget Equation: https://www.ntia.gov/files/ntia/publications/degradationhandbook_jsc-cr-06-072.pdf
4. Project implementation: [`src/telecom_toolkit/link_budget.py`](../../src/telecom_toolkit/link_budget.py)
5. Project tests: [`tests/test_toolkit.py`](../../tests/test_toolkit.py)
