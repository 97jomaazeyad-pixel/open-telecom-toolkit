"""Streamlit dashboard for Open Telecom Network Toolkit."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import streamlit as st
from telecom_toolkit.coverage import cell_radius_km, cells_needed
from telecom_toolkit.link_budget import link_margin_db, received_power_dbm
from telecom_toolkit.propagation import fspl_db

st.set_page_config(
    page_title="Open Telecom Network Toolkit",
    page_icon="📡",
    layout="wide",
)
st.title("📡 Open Telecom Network Toolkit")
st.caption(
    "Educational RF planning calculators. Results are estimates, not a "
    "substitute for drive testing or a calibrated propagation study."
)

fspl_tab, link_tab, coverage_tab = st.tabs(
    ["FSPL", "Link Budget", "Coverage"]
)

with fspl_tab:
    st.subheader("Free Space Path Loss")
    col1, col2 = st.columns(2)
    distance = col1.number_input(
        "Distance (km)", min_value=0.01, value=1.0, step=0.1
    )
    frequency = col2.number_input(
        "Frequency (MHz)", min_value=1.0, value=900.0, step=10.0
    )
    st.metric("FSPL", f"{fspl_db(distance, frequency):.2f} dB")
    st.caption(
        "Ideal free-space loss only. Buildings, terrain, antenna gains, "
        "feeder losses, and multipath are not included in FSPL."
    )

with link_tab:
    st.subheader("Received Power and Link Margin")
    col1, col2, col3 = st.columns(3)
    tx_power = col1.number_input("TX power (dBm)", value=30.0)
    tx_gain = col2.number_input("TX antenna gain (dBi)", value=15.0)
    rx_gain = col3.number_input("RX antenna gain (dBi)", value=0.0)

    col1, col2, col3 = st.columns(3)
    link_distance = col1.number_input(
        "Distance (km)", min_value=0.01, value=1.0, key="link_distance"
    )
    link_frequency = col2.number_input(
        "Frequency (MHz)", min_value=1.0, value=900.0, key="link_frequency"
    )
    other_losses = col3.number_input(
        "Other losses (dB)", min_value=0.0, value=2.0,
        help="Combined additional losses such as feeder and connector losses."
    )
    sensitivity = st.number_input(
        "Receiver sensitivity (dBm)", value=-100.0,
        help="Use the receiver's specified sensitivity for the selected mode and bandwidth."
    )
    rx_power = received_power_dbm(
        tx_power, tx_gain, rx_gain, link_distance, link_frequency, other_losses
    )
    margin = link_margin_db(rx_power, sensitivity)
    st.metric("Received power", f"{rx_power:.2f} dBm")
    st.metric(
        "Link margin",
        f"{margin:.2f} dB",
        delta="PASS" if margin >= 0 else "FAIL",
    )
    st.caption(
        "Positive margin means estimated received power is above the "
        "entered receiver-sensitivity threshold. This simplified budget "
        "does not calculate interference, SINR, throughput, or availability."
    )

with coverage_tab:
    st.subheader("Hata-family Coverage Estimate")
    model = st.selectbox(
        "Propagation model", ["Okumura-Hata", "COST-231 Hata"]
    )

    city = None
    if model == "Okumura-Hata":
        frequency = st.number_input(
            "Frequency (MHz)",
            min_value=150.0,
            max_value=1500.0,
            value=900.0,
            key="hata_frequency",
        )
        environment_labels = {
            "Urban (small/medium city)": "urban",
            "Suburban": "suburban",
            "Open area": "open",
        }
        environment = st.selectbox(
            "Environment", list(environment_labels.keys())
        )
        city = environment_labels[environment]
        st.caption(
            "Okumura-Hata range: 150–1500 MHz, 1–20 km, BS height "
            "30–200 m, MS height 1–10 m. Urban uses the small/medium-city "
            "mobile-height correction."
        )
    else:
        frequency = st.number_input(
            "Frequency (MHz)",
            min_value=1500.0,
            max_value=2000.0,
            value=1800.0,
            key="cost231_frequency",
        )
        st.caption(
            "COST-231 Hata range: 1500–2000 MHz, 1–20 km, BS height "
            "30–200 m, MS height 1–10 m."
        )

    base_height = st.number_input(
        "Base station height (m)", min_value=30.0, max_value=200.0, value=50.0
    )
    mobile_height = st.number_input(
        "Mobile height (m)", min_value=1.0, max_value=10.0, value=1.5
    )
    max_path_loss = st.number_input(
        "Maximum allowed path loss (dB)",
        min_value=50.0,
        value=140.0,
        help="The target must fall within the selected model's loss range for distances of 1–20 km."
    )
    target_area = st.number_input(
        "Target area (km²)", min_value=0.1, value=25.0
    )
    metropolitan = (
        st.checkbox("Metropolitan centre correction (+3 dB)")
        if model == "COST-231 Hata"
        else False
    )

    if st.button("Calculate coverage"):
        try:
            radius = cell_radius_km(
                max_path_loss,
                frequency,
                base_height,
                mobile_height,
                model="hata" if model == "Okumura-Hata" else "cost231",
                metropolitan=metropolitan,
                city=city,
            )
            count = cells_needed(target_area, radius)
            st.metric("Estimated cell radius", f"{radius:.2f} km")
            st.metric("Estimated cell count", str(count))
            st.caption(
                "Cell count assumes equal regular hexagons with radius "
                "measured from cell centre to vertex. It is not a base-station "
                "site count and does not model overlap, boundary losses, "
                "terrain, clutter, antenna patterns, traffic, or interference."
            )
        except ValueError as exc:
            st.error(str(exc))
