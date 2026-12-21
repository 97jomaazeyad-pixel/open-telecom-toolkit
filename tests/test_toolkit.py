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


def test_link_budget_and_margin():
    rx = received_power_dbm(30, 15, 0, 1, 900, 2)
    assert rx == pytest.approx(-48.52, abs=0.02)
    assert link_margin_db(rx, -100) == pytest.approx(51.48, abs=0.02)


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
    target_loss = hata_path_loss_db(5, 900, 50, 1.5)
    radius = cell_radius_km(target_loss, 900, 50, 1.5, model="hata")
    assert radius == pytest.approx(5.0, abs=1e-6)


def test_cost231_radius_inverse_recovers_distance():
    target_loss = cost231_hata_path_loss_db(5, 1800, 50, 1.5, metropolitan=True)
    radius = cell_radius_km(target_loss, 1800, 50, 1.5, model="cost231", metropolitan=True)
    assert radius == pytest.approx(5.0, abs=1e-6)


def test_radius_rejects_loss_outside_model_distance_range():
    with pytest.raises(ValueError):
        cell_radius_km(10, 900, 50, 1.5, model="hata")


def test_cost231_rejects_out_of_range_frequency():
    with pytest.raises(ValueError):
        cost231_hata_path_loss_db(2, 900, 50, 1.5)


def test_cells_needed_rejects_nonpositive_area():
    with pytest.raises(ValueError):
        cells_needed(0, 2)
