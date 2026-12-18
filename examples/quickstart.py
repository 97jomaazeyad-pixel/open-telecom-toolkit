"""Reproducible examples for Open Telecom Network Toolkit.

Install the project with: python -m pip install -e ".[dashboard,test]"
Run with: python examples/quickstart.py
"""
from telecom_toolkit.propagation import fspl_db, hata_path_loss_db, cost231_hata_path_loss_db
from telecom_toolkit.link_budget import received_power_dbm, link_margin_db
from telecom_toolkit.coverage import cell_radius_km, cells_needed

# FSPL: 1 km at 900 MHz.
print(f"FSPL: {fspl_db(1.0, 900.0):.2f} dB")

# Illustrative link budget. TX/RX gains and other losses are in dB/dBi.
rx_power = received_power_dbm(30.0, 15.0, 0.0, 1.0, 900.0, 2.0)
margin = link_margin_db(rx_power, -100.0)
print(f"Received power: {rx_power:.2f} dBm")
print(f"Link margin: {margin:.2f} dB")

# Hata-family examples. Inputs must remain within each model range.
hata_loss = hata_path_loss_db(5.0, 900.0, 50.0, 1.5, city="urban")
cost_loss = cost231_hata_path_loss_db(5.0, 1800.0, 50.0, 1.5, metropolitan=False)
print(f"Okumura-Hata path loss: {hata_loss:.2f} dB")
print(f"COST-231 Hata path loss: {cost_loss:.2f} dB")

# Invert the path-loss estimate and estimate ideal hexagonal cell count.
radius = cell_radius_km(hata_loss, 900.0, 50.0, 1.5, model="hata")
print(f"Inverted Hata radius: {radius:.2f} km")
print(f"Idealized cell count for 25 km^2: {cells_needed(25.0, radius)}")
