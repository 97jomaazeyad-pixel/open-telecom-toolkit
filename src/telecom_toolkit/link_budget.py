"""Basic link-budget helpers."""
from .propagation import fspl_db

def received_power_dbm(tx_power_dbm, tx_gain_dbi, rx_gain_dbi, distance_km, freq_mhz, other_losses_db=0.0):
    return float(tx_power_dbm) + float(tx_gain_dbi) + float(rx_gain_dbi) - fspl_db(distance_km, freq_mhz) - float(other_losses_db)

def link_margin_db(received_power, receiver_sensitivity_dbm):
    return float(received_power) - float(receiver_sensitivity_dbm)
