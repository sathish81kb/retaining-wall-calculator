import streamlit as st
import math

st.set_page_config(page_title="Retaining Wall Calculator", page_icon="🏗️", layout="wide")

st.title("🏗️ Retaining Wall Design Calculator")
st.markdown("**Based on Rankine's Earth Pressure Theory**")
st.markdown("---")

# SIDEBAR INPUTS
st.sidebar.header("📐 Input Parameters")

st.sidebar.subheader("Wall Geometry")
H = st.sidebar.number_input("Wall Height, H (m)", 1.0, 20.0, 5.0, 0.5)
B = st.sidebar.number_input("Base Width, B (m)", 1.0, 15.0, 3.5, 0.5)
t_stem = st.sidebar.number_input("Stem Thickness (m)", 0.2, 2.0, 0.4, 0.1)
t_base = st.sidebar.number_input("Base Thickness (m)", 0.2, 2.0, 0.4, 0.1)

st.sidebar.subheader("Soil Properties")
gamma = st.sidebar.number_input("Soil Unit Weight (kN/m³)", 14.0, 22.0, 18.0, 0.5)
phi = st.sidebar.number_input("Friction Angle (degrees)", 20.0, 45.0, 30.0, 1.0)
q = st.sidebar.number_input("Surcharge (kN/m²)", 0.0, 50.0, 10.0, 5.0)

st.sidebar.subheader("Material Properties")
gamma_c = st.sidebar.number_input("Concrete Unit Weight (kN/m³)", 23.0, 26.0, 25.0, 0.5)
mu = st.sidebar.number_input("Friction Coefficient", 0.3, 0.8, 0.5, 0.05)
SBC = st.sidebar.number_input("Bearing Capacity (kN/m²)", 50.0, 500.0, 200.0, 25.0)

# CALCULATIONS
phi_rad = math.radians(phi)
Ka = (1 - math.sin(phi_rad)) / (1 + math.sin(phi_rad))
Kp = (1 + math.sin(phi_rad)) / (1 + math.sin(phi_rad))

Pa_soil = 0.5 * Ka * gamma * H**2
Pa_surcharge = Ka * q * H
Pa_total = Pa_soil + Pa_surcharge

Mo = (Pa_soil * H/3) + (Pa_surcharge * H/2)

W_stem = t_stem * H * gamma_c
W_base = B * t_base * gamma_c
heel_length = B - t_stem
W_soil_heel = heel_length * H * gamma
W_total = W_stem + W_base + W_soil_heel

Mr = (W_stem * t_stem/2) + (W_base * B/2) + (W_soil_heel * (t_stem + heel_length/2))

FOS_overturning = Mr / Mo if Mo > 0 else 999
FOS_sliding = (mu * W_total) / Pa_total if Pa_total > 0 else 999

x_bar = (Mr - Mo) / W_total
e = (B / 2) - x_bar
p_max = (W_total / B) * (1 + (6 * e / B))
p_min = (W_total / B) * (1 - (6 * e / B))
FOS_bearing = SBC / p_max if p_max > 0 else 999

# DISPLAY RESULTS
col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("🔹 Earth Pressure")
    st.metric("Ka (Active)", f"{Ka:.4f}")
    st.metric("Pa (Total)", f"{Pa_total:.2f} kN/m")

with col2:
    st.subheader("🔹 Weights")
    st.metric("W (Total)", f"{W_total:.2f} kN/m")
    st.metric("Mo", f"{Mo:.2f} kN-m")
    st.metric("Mr", f"{Mr:.2f} kN-m")

with col3:
    st.subheader("🔹 Bearing")
    st.metric("p_max", f"{p_max:.2f} kN/m²")
    st.metric("p_min", f"{p_min:.2f} kN/m²")

st.markdown("---")
st.subheader("🛡️ Stability Check")

col4, col5, col6 = st.columns(3)

with col4:
    st.metric("FOS Overturning", f"{FOS_overturning:.2f}")
    if FOS_overturning >= 2.0:
        st.success("✅ SAFE (≥2.0)")
    else:
        st.error("❌ UNSAFE (<2.0)")

with col5:
    st.metric("FOS Sliding", f"{FOS_sliding:.2f}")
    if FOS_sliding >= 1.5:
        st.success("✅ SAFE (≥1.5)")
    else:
        st.error("❌ UNSAFE (<1.5)")

with col6:
    st.metric("FOS Bearing", f"{FOS_bearing:.2f}")
    if FOS_bearing >= 3.0:
        st.success("✅ SAFE (≥3.0)")
    else:
        st.error("❌ UNSAFE (<3.0)")

st.markdown("---")
if FOS_overturning >= 2.0 and FOS_sliding >= 1.5 and FOS_bearing >= 3.0:
    st.success("## ✅ DESIGN IS ADEQUATE")
else:
    st.error("## ❌ DESIGN NEEDS REVISION")
