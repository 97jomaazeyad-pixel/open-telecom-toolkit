import math
import pytest
from telecom_toolkit.propagation import fspl_db, hata_path_loss_db, cost231_hata_path_loss_db
from telecom_toolkit.link_budget import received_power_dbm, link_margin_db
from telecom_toolkit.coverage import cells_needed

def test_fspl_known_value():
    assert fspl_db(1, 900) == pytest.approx(91.52, abs=0.02)

def test_fspl_rejects_zero_distance():
    with pytest.raises(ValueError): fspl_db(0, 900)

def test_link_budget_and_margin():
    rx = received_power_dbm(30, 15, 0, 1, 900, 2)
    assert rx == pytest.approx(-48.52, abs=0.02)
    assert link_margin_db(rx, -100) == pytest.approx(51.48, abs=0.02)

def test_hata_returns_finite_value():
    assert math.isfinite(hata_path_loss_db(1, 900, 50, 1.5))

def test_hata_rejects_out_of_range_frequency():
    with pytest.raises(ValueError): hata_path_loss_db(1, 1800, 50, 1.5)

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
