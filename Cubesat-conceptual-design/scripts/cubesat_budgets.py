import numpy as np
import matplotlib.pyplot as plt

# =============================================================================
# 1. MISSION & CAD PARAMETERS (From SolidWorks Mass Properties)
# =============================================================================
# Orbit: 500 km Sun-Synchronous Orbit (SSO)
h_km = 500.0
R_E = 6378.137          # Earth radius [km]
mu = 398600.4418        # Earth gravitational parameter [km^3/s^2]
a_km = R_E + h_km       # Semi-major axis [km]

# Verified SI Inertia Tensor at CG [kg*m^2]
I_xx = 0.02520          # Pitch (worst-case axis)
I_yy = 0.00509          # Roll (longitudinal axis)
I_zz = 0.02503          # Yaw

# =============================================================================
# 2. ADCS SIZING (Bang-Bang Slew & Gravity-Gradient Disturbance)
# =============================================================================
slew_angle_deg = 30.0
slew_time_s = 30.0
theta_rad = np.deg2rad(slew_angle_deg)

tau_slew = (4 * I_xx * theta_rad) / (slew_time_s ** 2)          # [N*m]
H_slew = (2 * I_xx * theta_rad) / slew_time_s                   # [N*m*s]
tau_gg = (3 * (mu * 1e9) / (2 * (a_km * 1e3) ** 3)) * abs(I_xx - I_yy)  # [N*m]

# Sweep slew time for plotting
t_sweep = np.linspace(15, 60, 100)
tau_sweep_mNm = ((4 * I_xx * theta_rad) / (t_sweep ** 2)) * 1e3

# =============================================================================
# 3. ORBIT-AVERAGE POWER & BATTERY BUDGET (4x 3U Body-Mounted Panels)
# =============================================================================
T_orbit_s = 2 * np.pi * np.sqrt((a_km ** 3) / mu)
T_orbit_min = T_orbit_s / 60.0

# Worst-case cylindrical shadow eclipse fraction
eclipse_frac = (1 / np.pi) * np.arcsin(R_E / a_km)
T_eclipse_min = T_orbit_min * eclipse_frac
T_sun_min = T_orbit_min - T_eclipse_min

# Solar generation (7 GaAs cells/face @ ~1.2 W/cell -> 8.4 W peak per face)
P_peak_face = 8.4       # [W]
eta_eps = 0.85          # EPS conversion efficiency
P_gen_avg = P_peak_face * (T_sun_min / T_orbit_min) * eta_eps

# Subsystem Loads: (Name, Peak Power [W], Duty Cycle [0-1])
subsystems = [
    ("C&DH",      0.5, 1.00),
    ("EPS",       0.2, 1.00),
    ("ADCS",      1.5, 1.00),
    ("Comm (RX)", 0.3, 0.90),
    ("Comm (TX)", 3.0, 0.10),
    ("Payload",   4.0, 0.15),
]
names = [s[0] for s in subsystems]
avg_loads = [s[1] * s[2] for s in subsystems]
P_load_avg = sum(avg_loads)
power_margin_pct = ((P_gen_avg - P_load_avg) / P_gen_avg) * 100.0

# Battery Sizing (4x 18650 Li-Ion cells, ~3.6V, 2.6Ah each -> ~37.4 Wh pack)
battery_capacity_Wh = 37.4
E_eclipse_Wh = P_load_avg * (T_eclipse_min / 60.0) / eta_eps
DoD_pct = (E_eclipse_Wh / battery_capacity_Wh) * 100.0

# =============================================================================
# 4. S-BAND RF LINK BUDGET (Downlink @ 2.2 GHz, 1 Mbps)
# =============================================================================
f_Hz = 2.2e9
c = 2.99792458e8
R_b = 1e6               # Data rate [bps]
P_tx_dBW = 10 * np.log10(2.0)   # 2.0 W TX -> 3.01 dBW
G_tx_dBi = 6.0          # S-band patch antenna on CubeSat
G_rx_dBi = 24.0         # ~2.4 m ground station dish
L_misc_dB = 2.0         # Cable, pointing, polarization, atmospheric losses
T_sys_K = 300.0         # Ground station system noise temp [K]
k_dB = -228.6           # Boltzmann constant [dBW/(K*Hz)]
EbN0_req_dB = 6.0       # QPSK + FEC + implementation margin

def calc_ebn0(elev_deg):
    el = np.deg2rad(elev_deg)
    slant_km = np.sqrt((R_E * np.sin(el))**2 + 2*R_E*h_km + h_km**2) - R_E * np.sin(el)
    fspl_dB = 20 * np.log10(4 * np.pi * (slant_km * 1e3) * f_Hz / c)
    ebn0 = (P_tx_dBW + G_tx_dBi + G_rx_dBi - fspl_dB - L_misc_dB
            - k_dB - 10 * np.log10(T_sys_K) - 10 * np.log10(R_b))
    return slant_km, fspl_dB, ebn0

elev_min = 10.0
slant_10, fspl_10, ebn0_10 = calc_ebn0(elev_min)
link_margin_10 = ebn0_10 - EbN0_req_dB

elev_sweep = np.linspace(5, 90, 100)
_, _, ebn0_sweep = calc_ebn0(elev_sweep)

# =============================================================================
# 5. PRINT SUMMARY & GENERATE PORTFOLIO PLOTS
# =============================================================================
print(f"--- ORBIT ({h_km:.0f} km SSO) ---")
print(f"Period: {T_orbit_min:.1f} min | Sun: {T_sun_min:.1f} min | Max Eclipse: {T_eclipse_min:.1f} min\n")

print("--- ADCS SIZING (30 deg in 30 s) ---")
print(f"Slew Torque:     {tau_slew*1e3:.4f} mN*m")
print(f"Peak Momentum:   {H_slew*1e3:.4f} mN*m*s")
print(f"Gravity-Grad:    {tau_gg*1e6:.4f} uN*m\n")

print("--- POWER & BATTERY BUDGET ---")
print(f"Orbit-Avg Gen:   {P_gen_avg:.2f} W")
print(f"Orbit-Avg Load:  {P_load_avg:.2f} W (Margin: {power_margin_pct:+.1f}%)")
print(f"Eclipse Energy:  {E_eclipse_Wh:.2f} Wh | Battery DoD: {DoD_pct:.1f}% (Target < 20%)\n")

print("--- S-BAND LINK BUDGET (2.2 GHz, 1 Mbps @ 10 deg Elev) ---")
print(f"Slant Range:     {slant_10:.1f} km | FSPL: {fspl_10:.1f} dB")
print(f"Received Eb/N0:  {ebn0_10:.2f} dB | Margin: {link_margin_10:+.2f} dB (Target > 3 dB)")

# 3-Panel Summary Figure
fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
fig.suptitle("3U CubeSat Subsystem Budgets (500 km SSO)", fontsize=13, fontweight="bold")

# Plot 1: ADCS Torque vs. Slew Time
axes[0].plot(t_sweep, tau_sweep_mNm, color="#1f77b4", lw=2)
axes[0].scatter([slew_time_s], [tau_slew*1e3], color="red", zorder=5, label=f"30s Slew ({tau_slew*1e3:.3f} mN·m)")
axes[0].set_title("ADCS Pitch Slew Torque (30°)")
axes[0].set_xlabel("Slew Time (s)")
axes[0].set_ylabel("Required Torque (mN·m)")
axes[0].grid(True, linestyle="--", alpha=0.6)
axes[0].legend()

# Plot 2: Power Budget Breakdown
bars = axes[1].bar(names, avg_loads, color="#2ca02c", alpha=0.85)
axes[1].axhline(P_gen_avg, color="orange", linestyle="--", lw=2, label=f"Gen Avg ({P_gen_avg:.2f} W)")
axes[1].set_title(f"Orbit-Avg Power ({P_load_avg:.2f} W / {P_gen_avg:.2f} W)")
axes[1].set_ylabel("Power (W)")
axes[1].tick_params(axis="x", rotation=30)
axes[1].grid(True, axis="y", linestyle="--", alpha=0.6)
axes[1].legend()

# Plot 3: RF Link Budget vs. Elevation Angle
axes[2].plot(elev_sweep, ebn0_sweep, color="#9467bd", lw=2, label="Received $E_b/N_0$")
axes[2].axhline(EbN0_req_dB, color="red", linestyle="--", lw=1.5, label=f"Required ({EbN0_req_dB:.1f} dB)")
axes[2].axvline(elev_min, color="gray", linestyle=":", lw=1.5, label=f"Min Elev ({elev_min:.0f}°)")
axes[2].set_title(f"S-Band Downlink Margin (+{link_margin_10:.1f} dB @ 10°)")
axes[2].set_xlabel("Elevation Angle (deg)")
axes[2].set_ylabel("$E_b/N_0$ (dB)")
axes[2].grid(True, linestyle="--", alpha=0.6)
axes[2].legend()

plt.tight_layout()
plt.savefig("cubesat_budgets_summary.png", dpi=300)
plt.show()
