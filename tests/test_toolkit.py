import math

import pytest

from telecom_toolkit.propagation import (
    cost231_hata_path_loss_db,
    fspl_db,
    hata_path_loss_db,
)
from telecom_toolkit.link_budget import link_margin_db, received_power_dbm
from telecom_toolkit.coverage import cell_radius_km, cells_needed


@pytest.mark.parametrize(
    ("distance_km", "freq_mhz", "expected_db"),
    [
        (1, 900, 91.52),
        (1, 1800, 97.55),
        (5, 900, 105.50),
        (0.5, 900, 85.50),
    ],
)
def test_fspl_reference_cases(distance_km, freq_mhz, expected_db):
    assert fspl_db(distance_km, freq_mhz) == pytest.approx(expected_db, abs=0.01)


@pytest.mark.parametrize(
    "distance_km",
    [0, -1, float("inf"), float("-inf"), float("nan")],
)
def test_fspl_rejects_invalid_distance(distance_km):
    with pytest.raises(ValueError):
        fspl_db(distance_km, 900)


@pytest.mark.parametrize(
    "freq_mhz",
    [0, -1, float("inf"), float("-inf"), float("nan")],
)
def test_fspl_rejects_invalid_frequency(freq_mhz):
    with pytest.raises(ValueError):
        fspl_db(1, freq_mhz)


@pytest.mark.parametrize(
    (
        "tx_power_dbm",
        "tx_gain_dbi",
        "rx_gain_dbi",
        "distance_km",
        "freq_mhz",
        "other_losses_db",
        "receiver_sensitivity_dbm",
        "expected_rx_dbm",
        "expected_margin_db",
    ),
    [
        (30, 15, 0, 1, 900, 2, -100, -48.52, 51.48),
        (20, 2, 3, 0.5, 1800, 1.5, -90, -68.02, 21.98),
        (43, 18, 2, 5, 900, 3, -95, -45.50, 49.50),
        (10, 0, 0, 1, 900, 0, -100, -81.52, 18.48),
    ],
)
def test_link_budget_reference_cases(
    tx_power_dbm,
    tx_gain_dbi,
    rx_gain_dbi,
    distance_km,
    freq_mhz,
    other_losses_db,
    receiver_sensitivity_dbm,
    expected_rx_dbm,
    expected_margin_db,
):
    received = received_power_dbm(
        tx_power_dbm,
        tx_gain_dbi,
        rx_gain_dbi,
        distance_km,
        freq_mhz,
        other_losses_db,
    )
    assert received == pytest.approx(expected_rx_dbm, abs=0.01)
    assert link_margin_db(received, receiver_sensitivity_dbm) == pytest.approx(
        expected_margin_db, abs=0.01
    )


@pytest.mark.parametrize(
    "field",
    ["tx_power_dbm", "tx_gain_dbi", "rx_gain_dbi", "other_losses_db"],
)
@pytest.mark.parametrize("bad_value", [float("inf"), float("-inf"), float("nan")])
def test_received_power_rejects_non_finite_budget_terms(field, bad_value):
    values = {
        "tx_power_dbm": 30,
        "tx_gain_dbi": 15,
        "rx_gain_dbi": 0,
        "distance_km": 1,
        "freq_mhz": 900,
        "other_losses_db": 2,
    }
    values[field] = bad_value
    with pytest.raises(ValueError):
        received_power_dbm(**values)


@pytest.mark.parametrize(
    "field",
    ["received_power", "receiver_sensitivity_dbm"],
)
@pytest.mark.parametrize("bad_value", [float("inf"), float("-inf"), float("nan")])
def test_link_margin_rejects_non_finite_inputs(field, bad_value):
    values = {"received_power": -80, "receiver_sensitivity_dbm": -100}
    values[field] = bad_value
    with pytest.raises(ValueError):
        link_margin_db(**values)


def test_hata_returns_finite_value():
    assert math.isfinite(hata_path_loss_db(1, 900, 50, 1.5))


def test_hata_rejects_out_of_range_frequency():
    with pytest.raises(ValueError):
        hata_path_loss_db(1, 1800, 50, 1.5)


def test_cost231_metropolitan_adds_three_db():
    rural = cost231_hata_path_loss_db(2, 1800, 50, 1.5)
    metro = cost231_hata_path_loss_db(2, 1800, 50, 1.5, metropolitan=True)
    assert metro - rural == pytest.approx(3)


def test_cells_needed():
    assert cells_needed(25, 3.11) == 1


def test_hata_area_corrections_reduce_urban_loss():
    urban = hata_path_loss_db(5, 900, 50, 1.5, city="urban")
    suburban = hata_path_loss_db(5, 900, 50, 1.5, city="suburban")
    open_area = hata_path_loss_db(5, 900, 50, 1.5, city="open")
    assert suburban < urban
    assert open_area < urban


@pytest.mark.parametrize(
    ("city", "expected_db"),
    [("urban", 146.94277), ("suburban", 137.00017), ("open", 118.43636)],
)
def test_hata_reference_values(city, expected_db):
    assert hata_path_loss_db(5, 900, 50, 1.5, city=city) == pytest.approx(expected_db, abs=0.01)


def test_cost231_reference_value():
    assert cost231_hata_path_loss_db(5, 1800, 50, 1.5) == pytest.approx(156.73644, abs=0.01)


def test_hata_radius_inverse_recovers_distance():
    # Independently evaluated Hata equation at 5 km, 900 MHz, hb=50 m, hm=1.5 m.
    target_loss = 146.94277453884794
    radius = cell_radius_km(target_loss, 900, 50, 1.5, model="hata")
    assert radius == pytest.approx(5.0, abs=1e-8)


def test_cost231_radius_inverse_recovers_distance():
    # Independently evaluated COST-231 Hata equation at 5 km, including Cm=3 dB.
    target_loss = 159.73643571530752
    radius = cell_radius_km(
        target_loss, 1800, 50, 1.5, model="cost231", metropolitan=True
    )
    assert radius == pytest.approx(5.0, abs=1e-8)


def test_radius_rejects_loss_outside_model_distance_range():
    with pytest.raises(ValueError):
        cell_radius_km(10, 900, 50, 1.5, model="hata")


def test_cost231_rejects_out_of_range_frequency():
    with pytest.raises(ValueError):
        cost231_hata_path_loss_db(2, 900, 50, 1.5)


def test_cells_needed_rejects_nonpositive_area():
    with pytest.raises(ValueError):
        cells_needed(0, 2)



@pytest.mark.parametrize(
    ("distance_km", "freq_mhz", "base_height_m", "mobile_height_m", "expected_db"),
    [
        (1, 150, 30, 1, 106.96373),
        (20, 1500, 200, 10, 135.86146),
    ],
)
def test_hata_boundary_reference_cases(
    distance_km, freq_mhz, base_height_m, mobile_height_m, expected_db
):
    result = hata_path_loss_db(
        distance_km, freq_mhz, base_height_m, mobile_height_m
    )
    assert result == pytest.approx(expected_db, abs=0.01)


@pytest.mark.parametrize(
    ("distance_km", "freq_mhz", "base_height_m", "mobile_height_m", "expected_db"),
    [
        (1, 1500, 30, 1, 134.91668),
        (20, 2000, 200, 10, 140.25041),
    ],
)
def test_cost231_boundary_reference_cases(
    distance_km, freq_mhz, base_height_m, mobile_height_m, expected_db
):
    result = cost231_hata_path_loss_db(
        distance_km, freq_mhz, base_height_m, mobile_height_m
    )
    assert result == pytest.approx(expected_db, abs=0.01)


@pytest.mark.parametrize(
    ("field", "bad_value"),
    [
        ("distance_km", 0.99),
        ("distance_km", 20.01),
        ("freq_mhz", 149.9),
        ("freq_mhz", 1500.1),
        ("base_height_m", 29.9),
        ("base_height_m", 200.1),
        ("mobile_height_m", 0.9),
        ("mobile_height_m", 10.1),
    ],
)
def test_hata_rejects_values_outside_each_applicability_range(field, bad_value):
    values = {
        "distance_km": 5,
        "freq_mhz": 900,
        "base_height_m": 50,
        "mobile_height_m": 1.5,
    }
    values[field] = bad_value
    with pytest.raises(ValueError):
        hata_path_loss_db(**values)


@pytest.mark.parametrize(
    ("field", "bad_value"),
    [
        ("distance_km", 0.99),
        ("distance_km", 20.01),
        ("freq_mhz", 1499.9),
        ("freq_mhz", 2000.1),
        ("base_height_m", 29.9),
        ("base_height_m", 200.1),
        ("mobile_height_m", 0.9),
        ("mobile_height_m", 10.1),
    ],
)
def test_cost231_rejects_values_outside_each_applicability_range(field, bad_value):
    values = {
        "distance_km": 5,
        "freq_mhz": 1800,
        "base_height_m": 50,
        "mobile_height_m": 1.5,
    }
    values[field] = bad_value
    with pytest.raises(ValueError):
        cost231_hata_path_loss_db(**values)


def test_hata_rejects_unsupported_city_label():
    with pytest.raises(ValueError):
        hata_path_loss_db(5, 900, 50, 1.5, city="large_city")



@pytest.mark.parametrize(
    (
        "target_loss",
        "freq_mhz",
        "base_height_m",
        "mobile_height_m",
        "expected_distance_km",
    ),
    [
        (106.96373357583651, 150, 30, 1, 1.0),
        (135.86146387005437, 1500, 200, 10, 20.0),
    ],
)
def test_hata_radius_inverse_at_model_boundaries(
    target_loss, freq_mhz, base_height_m, mobile_height_m, expected_distance_km
):
    radius = cell_radius_km(
        target_loss,
        freq_mhz,
        base_height_m,
        mobile_height_m,
        model="hata",
    )
    assert radius == pytest.approx(expected_distance_km, abs=1e-8)


@pytest.mark.parametrize(
    (
        "target_loss",
        "freq_mhz",
        "base_height_m",
        "mobile_height_m",
        "expected_distance_km",
    ),
    [
        (134.91667992092746, 1500, 30, 1, 1.0),
        (140.25041171258434, 2000, 200, 10, 20.0),
    ],
)
def test_cost231_radius_inverse_at_model_boundaries(
    target_loss, freq_mhz, base_height_m, mobile_height_m, expected_distance_km
):
    radius = cell_radius_km(
        target_loss,
        freq_mhz,
        base_height_m,
        mobile_height_m,
        model="cost231",
    )
    assert radius == pytest.approx(expected_distance_km, abs=1e-8)


@pytest.mark.parametrize("bad_target", [float("nan"), float("inf"), float("-inf")])
def test_cell_radius_rejects_non_finite_target_loss(bad_target):
    with pytest.raises(ValueError):
        cell_radius_km(bad_target, 900, 50, 1.5, model="hata")


@pytest.mark.parametrize("bad_model", [None, "unknown"])
def test_cell_radius_rejects_invalid_model_name(bad_model):
    with pytest.raises(ValueError):
        cell_radius_km(130, 900, 50, 1.5, model=bad_model)


@pytest.mark.parametrize(
    ("area_km2", "radius_km", "expected_cells"),
    [
        (100, 1, 39),
        (100, 2, 10),
        (1, 10, 1),
    ],
)
def test_cells_needed_uses_hexagon_area_and_rounds_up(
    area_km2, radius_km, expected_cells
):
    assert cells_needed(area_km2, radius_km) == expected_cells


@pytest.mark.parametrize(
    ("area_km2", "radius_km"),
    [
        (0, 1),
        (-1, 1),
        (float("inf"), 1),
        (float("nan"), 1),
        (1, 0),
        (1, -1),
        (1, float("inf")),
        (1, float("nan")),
    ],
)
def test_cells_needed_rejects_invalid_area_or_radius(area_km2, radius_km):
    with pytest.raises(ValueError):
        cells_needed(area_km2, radius_km)



@pytest.mark.parametrize(
    ("city", "target_loss_db"),
    [
        ("urban", 146.94277453884794),
        ("suburban", 137.00016729060548),
        ("open", 118.43635645098621),
    ],
)
def test_hata_radius_inverse_supports_each_environment(city, target_loss_db):
    radius = cell_radius_km(
        target_loss_db, 900, 50, 1.5, model="hata", city=city
    )
    assert radius == pytest.approx(5.0, abs=1e-8)


def test_hata_radius_inverse_rejects_unsupported_environment():
    with pytest.raises(ValueError):
        cell_radius_km(140, 900, 50, 1.5, model="hata", city="large_city")


def test_cost231_radius_inverse_rejects_hata_environment_argument():
    with pytest.raises(ValueError):
        cell_radius_km(160, 1800, 50, 1.5, model="cost231", city="urban")
