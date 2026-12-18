"""Hata-family radius inversion and idealized hexagonal cell count."""
import math
from .propagation import hata_path_loss_db, cost231_hata_path_loss_db

def cell_radius_km(max_path_loss_db, freq_mhz, base_height_m, mobile_height_m, model="hata", metropolitan=False):
    fn = hata_path_loss_db if model.lower() == "hata" else cost231_hata_path_loss_db if model.lower() == "cost231" else None
    if fn is None:
        raise ValueError("model must be 'hata' or 'cost231'")
    kw = {} if model.lower() == "hata" else {"metropolitan": metropolitan}
    lo, hi, target = 1.0, 20.0, float(max_path_loss_db)
    low_loss = fn(lo, freq_mhz, base_height_m, mobile_height_m, **kw)
    high_loss = fn(hi, freq_mhz, base_height_m, mobile_height_m, **kw)
    if not low_loss <= target <= high_loss:
        raise ValueError(f"Path loss must be between {low_loss:.2f} and {high_loss:.2f} dB for a radius between 1 and 20 km")
    for _ in range(80):
        mid = (lo + hi) / 2
        if fn(mid, freq_mhz, base_height_m, mobile_height_m, **kw) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2

def cells_needed(area_km2, radius_km):
    area, radius = float(area_km2), float(radius_km)
    if not math.isfinite(area) or not math.isfinite(radius) or area <= 0 or radius <= 0:
        raise ValueError("area and radius must be finite and positive")
    return math.ceil(area / (1.5 * math.sqrt(3) * radius**2))
