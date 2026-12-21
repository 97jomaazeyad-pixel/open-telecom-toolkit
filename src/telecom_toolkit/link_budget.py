"""Basic link-budget helpers."""
import math

from .propagation import fspl_db


def _finite_db(value, name):
    """Convert a dB-scale input to float and reject NaN or infinity."""
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{name} must be a finite number") from exc
    if not math.isfinite(number):
        raise ValueError(f"{name} must be a finite number")
    return number


def received_power_dbm(
    tx_power_dbm,
    tx_gain_dbi,
    rx_gain_dbi,
    distance_km,
    freq_mhz,
    other_losses_db=0.0,
):
    """Estimate received power in dBm using FSPL and a lumped extra-loss term.

    Power is in dBm; antenna gains and losses are in dB/dBi. The additional
    loss term may represent combined feeder, connector, or other link losses.
    """
    tx_power = _finite_db(tx_power_dbm, "tx_power_dbm")
    tx_gain = _finite_db(tx_gain_dbi, "tx_gain_dbi")
    rx_gain = _finite_db(rx_gain_dbi, "rx_gain_dbi")
    other_losses = _finite_db(other_losses_db, "other_losses_db")
    path_loss = fspl_db(distance_km, freq_mhz)
    return tx_power + tx_gain + rx_gain - path_loss - other_losses


def link_margin_db(received_power, receiver_sensitivity_dbm):
    """Return received power minus receiver sensitivity, in dB."""
    rx_power = _finite_db(received_power, "received_power")
    sensitivity = _finite_db(receiver_sensitivity_dbm, "receiver_sensitivity_dbm")
    return rx_power - sensitivity
