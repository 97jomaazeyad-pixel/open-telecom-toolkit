# Model assumptions and equations

This page records the equations implemented by the toolkit so reviewers can check units and assumptions. All logarithms below are base 10.

## Free-space path loss

FSPL (dB) = 32.44 + 20 log10(distance_km) + 20 log10(frequency_MHz)

The model assumes ideal free-space propagation and does not include terrain, clutter, antenna pattern, polarization mismatch, feeder loss, or multipath.

## Link budget

Received power (dBm) = TX power + TX antenna gain + RX antenna gain - FSPL - other losses.
Link margin (dB) = received power - receiver sensitivity.

The current dashboard uses FSPL as the path-loss term. This is a simplified line-of-sight budget and is not a full cellular link budget.

## Okumura-Hata

The implemented urban baseline uses the small/medium-city mobile antenna correction:

a(hm) = (1.1 log10(f) - 0.7) hm - (1.56 log10(f) - 0.8)
Lurban = 69.55 + 26.16 log10(f) - 13.82 log10(hb) - a(hm)
         + (44.9 - 6.55 log10(hb)) log10(d)

Here f is MHz, hb and hm are metres, and d is kilometres. The suburban and open-area corrections are:

Lsuburban = Lurban - 2 [log10(f / 28)]^2 - 5.4
Lopen = Lurban - 4.78 [log10(f)]^2 + 18.33 log10(f) - 40.94

The conventional limits enforced here are 150–1500 MHz, 1–20 km, base-station height 30–200 m, and mobile height 1–10 m. The dense/large-city mobile-height correction variant is not currently exposed; the urban option means the small/medium-city baseline.

## COST-231 Hata

LCOST = 46.3 + 33.9 log10(f) - 13.82 log10(hb) - a(hm)
        + (44.9 - 6.55 log10(hb)) log10(d) + Cm

The conventional limits enforced here are 1500–2000 MHz, 1–20 km, base-station height 30–200 m, and mobile height 1–10 m. Cm is 3 dB for a metropolitan centre and 0 dB otherwise.

## Cell radius and count

The radius function numerically inverts the distance term of the selected Hata-family formula by bisection. For Okumura–Hata, the optional city argument selects urban (default), suburban, or open-area correction. For COST-231 Hata, the metropolitan-centre correction is selected separately with the metropolitan flag; the Hata city argument does not apply. The function returns a result only when the target path loss corresponds to a distance between 1 and 20 km; the model inputs must also remain within the selected model's applicability ranges.

The estimated cell count uses an ideal regular hexagon. Here, radius means the hexagon's circumradius (centre to vertex), which is also the side length of a regular hexagon:

Area_per_hex_cell = (3 sqrt(3) / 2) * radius^2
Cell_count = ceil(target_area / Area_per_hex_cell)

The result is a geometric cell-count estimate, not a base-station site count. A site may serve multiple sectors, and actual site layouts are affected by overlap, irregular boundaries, sectorization, terrain, clutter, antenna patterns, traffic, and interference. The simplified area ratio does not model those effects or boundary losses.

## References

- [Altair WinProp: Okumura-Hata propagation model](https://help.altair.com/winprop/topics/winprop/user_guide/proman/propagation_models/proman_prop_model_hata.htm)
- [Altair WinProp: Hata-Okumura and COST-Hata model](https://help.altair.com/winprop/topics/winprop/user_guide/propagation_methods/propgation_models_terrain_hata_okmura_model.htm)
- COST 231 Final Report, Digital Mobile Radio: COST 231 View on the Evolution towards 3rd Generation Systems (European Commission, 1998).

These are empirical models. Their conventional applicability ranges do not guarantee local prediction accuracy. Validate against measurements and locally appropriate engineering guidance before using results for a real network.
