"""Hata-family radius inversion and idealized hexagonal cell count."""
import math

from .propagation import cost231_hata_path_loss_db, hata_path_loss_db


def _finite_number(value, name):
    """Convert a numeric input to float and reject NaN or infinity."""
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{name} must be a finite number") from exc
    if not math.isfinite(number):
        raise ValueError(f"{name} must be a finite number")
    return number


def cell_radius_km(
    max_path_loss_db,
    freq_mhz,
    base_height_m,
    mobile_height_m,
    model="hata",
    metropolitan=False,
    city=None,
):
    """Invert a Hata-family path-loss model for a radius between 1 and 20 km.

    For Okumura-Hata, city may be urban, suburban, or open. If omitted, the
    small/medium-city urban baseline is used. The COST-231 Hata variant uses
    its metropolitan flag instead; city must be omitted for that model.

    The path loss increases monotonically with distance over the supported
    Hata/COST-231 Hata ranges, so bisection is used.
    """
    if not isinstance(model, str):
        raise ValueError("model must be 'hata' or 'cost231'")
    model_name = model.strip().lower()
    if model_name == "hata":
        fn = hata_path_loss_db
        selected_city = "urban" if city is None else city
        if not isinstance(selected_city, str) or selected_city not in {
            "urban", "suburban", "open"
        }:
            raise ValueError("city must be 'urban', 'suburban', or 'open'")
        kwargs = {"city": selected_city}
    elif model_name == "cost231":
        if city is not None:
            raise ValueError("city applies only to the Okumura-Hata model")
        fn = cost231_hata_path_loss_db
        kwargs = {"metropolitan": metropolitan}
    else:
        raise ValueError("model must be 'hata' or 'cost231'")

    target = _finite_number(max_path_loss_db, "max_path_loss_db")
    lo, hi = 1.0, 20.0
    low_loss = fn(lo, freq_mhz, base_height_m, mobile_height_m, **kwargs)
    high_loss = fn(hi, freq_mhz, base_height_m, mobile_height_m, **kwargs)
    if not low_loss <= target <= high_loss:
        raise ValueError(
            f"Path loss must be between {low_loss:.2f} and {high_loss:.2f} dB "
            "for a radius between 1 and 20 km"
        )

    for _ in range(80):
        mid = (lo + hi) / 2
        if mid == lo or mid == hi:
            break
        if fn(mid, freq_mhz, base_height_m, mobile_height_m, **kwargs) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def cells_needed(area_km2, radius_km):
    """Estimate ideal regular-hexagon cell count for a target area.

    The radius is the regular hexagon's circumradius (centre to vertex);
    for a regular hexagon this equals its side length. The estimate rounds
    up and returns at least one cell for a positive target area.
    """
    area = _finite_number(area_km2, "area_km2")
    radius = _finite_number(radius_km, "radius_km")
    if area <= 0 or radius <= 0:
        raise ValueError("area and radius must be positive")

    cell_area = 1.5 * math.sqrt(3) * radius * radius
    if cell_area == 0:
        raise ValueError("radius is too small for a representable cell area")
    if math.isinf(cell_area):
        return 1

    count = area / cell_area
    if not math.isfinite(count):
        raise ValueError("required cell count exceeds the numeric range")
    return max(1, math.ceil(count))
