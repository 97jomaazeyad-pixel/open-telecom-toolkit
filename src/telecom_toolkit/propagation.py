"""Empirical propagation models for educational RF planning."""
import math

def _positive(value, name):
    value = float(value)
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be a finite positive number")
    return value

def fspl_db(distance_km, freq_mhz):
    """Free-space path loss in dB; distance km, frequency MHz."""
    d = _positive(distance_km, "distance_km")
    f = _positive(freq_mhz, "freq_mhz")
    return 32.44 + 20 * math.log10(d) + 20 * math.log10(f)

def _a_mobile(f, hm):
    return (1.1 * math.log10(f) - 0.7) * hm - (1.56 * math.log10(f) - 0.8)

def hata_path_loss_db(distance_km, freq_mhz, base_height_m, mobile_height_m, city="urban"):
    """Okumura-Hata path loss, conventional ranges: 150–1500 MHz, 1–20 km, BS 30–200 m, MS 1–10 m."""
    d, f, hb, hm = (_positive(distance_km, "distance_km"), _positive(freq_mhz, "freq_mhz"), _positive(base_height_m, "base_height_m"), _positive(mobile_height_m, "mobile_height_m"))
    if not (150 <= f <= 1500 and 1 <= d <= 20 and 30 <= hb <= 200 and 1 <= hm <= 10):
        raise ValueError("Inputs outside conventional Okumura-Hata applicability limits")
    if city not in {"urban", "suburban", "open"}:
        raise ValueError("city must be urban, suburban, or open")
    ahm = _a_mobile(f, hm)
    loss = 69.55 + 26.16*math.log10(f) - 13.82*math.log10(hb) - ahm + (44.9 - 6.55*math.log10(hb))*math.log10(d)
    if city == "suburban":
        loss -= 2*(math.log10(f/28))**2 - 5.4
    elif city == "open":
        loss -= 4.78*math.log10(f)**2 + 18.33*math.log10(f) - 40.94
    return loss

def cost231_hata_path_loss_db(distance_km, freq_mhz, base_height_m, mobile_height_m, metropolitan=False):
    """COST-231 Hata path loss, conventional ranges: 1500–2000 MHz, 1–20 km."""
    d, f, hb, hm = (_positive(distance_km, "distance_km"), _positive(freq_mhz, "freq_mhz"), _positive(base_height_m, "base_height_m"), _positive(mobile_height_m, "mobile_height_m"))
    if not (1500 <= f <= 2000 and 1 <= d <= 20 and 30 <= hb <= 200 and 1 <= hm <= 10):
        raise ValueError("Inputs outside conventional COST-231 Hata applicability limits")
    return 46.3 + 33.9*math.log10(f) - 13.82*math.log10(hb) - _a_mobile(f, hm) + (44.9 - 6.55*math.log10(hb))*math.log10(d) + (3 if metropolitan else 0)
