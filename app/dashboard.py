"""Streamlit dashboard for Open Telecom Network Toolkit."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import streamlit as st
from telecom_toolkit.propagation import fspl_db
from telecom_toolkit.link_budget import received_power_dbm, link_margin_db
from telecom_toolkit.coverage import cell_radius_km, cells_needed

st.set_page_config(page_title="Open Telecom Network Toolkit", page_icon="📡", layout="wide")
st.title("📡 Open Telecom Network Toolkit")
st.caption("Educational RF planning calculators. Results are estimates, not a substitute for drive testing or a calibrated propagation study.")

fspl_tab, link_tab, coverage_tab = st.tabs(["FSPL", "Link Budget", "Coverage"])

with fspl_tab:
    st.subheader("Free Space Path Loss")
    col1, col2 = st.columns(2)
    distance = col1.number_input("Distance (km)", min_value=0.01, value=1.0, step=0.1)
    frequency = col2.number_input("Frequency (MHz)", min_value=1.0, value=900.0, step=10.0)
    st.metric("FSPL", f"{fspl_db(distance, frequency):.2f} dB")

with link_tab:
    st.subheader("Received Power and Link Margin")
    col1, col2, col3 = st.columns(3)
    tx_power = col1.number_input("TX power (dBm)", value=30.0)
    tx_gain = col2.number_input("TX antenna gain (dBi)", value=15.0)
    rx_gain = col3.number_input("RX antenna gain (dBi)", value=0.0)
    col1, col2, col3 = st.columns(3)
    link_distance = col1.number_input("Distance (km)", min_value=0.01, value=1.0, key="link_distance")
    link_frequency = col2.number_input("Frequency (MHz)", min_value=1.0, value=900.0, key="link_frequency")
    other_losses = col3.number_input("Other losses (dB)", value=2.0)
    sensitivity = st.number_input("Receiver sensitivity (dBm)", value=-100.0)
    rx_power = received_power_dbm(tx_power, tx_gain, rx_gain, link_distance, link_frequency, other_losses)
    margin = link_margin_db(rx_power, sensitivity)
    st.metric("Received power", f"{rx_power:.2f} dBm")
    st.metric("Link margin", f"{margin:.2f} dB", delta="PASS" if margin >= 0 else "FAIL")

with coverage_tab:
    st.subheader("Hata-family Coverage Estimate")
    model = st.selectbox("Propagation model", ["Okumura-Hata", "COST-231 Hata"])
    if model == "Okumura-Hata":
        frequency = st.number_input("Frequency (MHz)", min_value=150.0, max_value=1500.0, value=900.0, key="hata_frequency")
        st.caption("Okumura-Hata conventional frequency range: 150–1500 MHz. The urban baseline uses the small/medium-city correction.")
    else:
        frequency = st.number_input("Frequency (MHz)", min_value=1500.0, max_value=2000.0, value=1800.0, key="cost231_frequency")
        st.caption("COST-231 Hata conventional frequency range: 1500–2000 MHz.")
    base_height = st.number_input("Base station height (m)", min_value=30.0, max_value=200.0, value=50.0)
    mobile_height = st.number_input("Mobile height (m)", min_value=1.0, max_value=10.0, value=1.5)
    max_path_loss = st.number_input("Maximum allowed path loss (dB)", min_value=50.0, value=140.0)
    target_area = st.number_input("Target area (km²)", min_value=0.1, value=25.0)
    metropolitan = st.checkbox("Metropolitan centre correction (COST-231 only)") if model == "COST-231 Hata" else False
    if st.button("Calculate coverage"):
        try:
            radius = cell_radius_km(max_path_loss, frequency, base_height, mobile_height, model="hata" if model == "Okumura-Hata" else "cost231", metropolitan=metropolitan)
            st.metric("Estimated cell radius", f"{radius:.2f} km")
            st.metric("Estimated cell count", str(cells_needed(target_area, radius)))
            st.caption("Idealized hexagonal estimate only. Real coverage depends on terrain, clutter, interference, antenna patterns, and link-budget assumptions.")
        except ValueError as exc:
            st.error(str(exc))
