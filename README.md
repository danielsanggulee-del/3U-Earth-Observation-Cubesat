# 3U Earth Observation & Climate Monitoring CubeSat

A flight-ready mechanical design, structural verification, and subsystem budgeting package for a **3U CubeSat** (`100 × 100 × 340.5 mm`) designed to house a multispectral Earth observation payload in a 500 km Sun-Synchronous Orbit (SSO).

## Key Specifications & Verification Summary

| Parameter | Design Value | Standard / Requirement | Status |
| :--- | :--- | :--- | :---: |
| **Form Factor** | `100.0 × 100.0 × 340.5 mm` | 3U CubeSat Spec (P-POD / CSD) | Pass |
| **Total Mass** | `2.82 kg` (`2,820 g`) | `≤ 4.00 kg` (`1.18 kg` margin) | Pass |
| **Center of Mass (CG)** | `(0.14, -150.70, -1.77) mm` | `±20.0 mm` from geometric center | Pass |
| **Primary Structure** | Aluminum 6061-T6 (`1.5 mm` rails) | Launch-grade aluminum alloy | Pass |
| **Modal Frequency (Mode 1)** | `> 100 Hz` (dispenser-constrained) | `> 100 Hz` launch requirement | Pass |
| **15G Static Launch Stress** | `5.56 MPa` max von Mises | `FOS ≈ 50` (Al 6061-T6 $\sigma_y \approx 275\text{ MPa}$) | Pass |
| **15G Max Deformation** | `0.0378 mm` | `< 1.0 mm` clearance | Pass |
| **Orbit-Avg Power Margin** | `3.37 W` load / `4.5 W` gen | `~25%` positive margin | Pass |

---

## Mechanical Architecture & Bill of Materials (BOM)
The satellite uses a monolithic Aluminum 6061-T6 3U skeleton with `6.0 mm` end-flanges, four body-mounted 3U solar panels (7 GaAs cells per side), and an interference-free internal avionics stack.

| Item | Component | Qty | Unit Mass (g) | Total Mass (g) | Primary Material / Composition |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 1 | cubesat frame | 1 | 300 | 300 | Aluminum 6061-T6 |
| 2 | Multispectral payload | 1 | 850 | 850 | Al 6061-T6 Housing / Optical Glass |
| 3 | ADCS Module | 1 | 550 | 550 | Al 6061-T6 / Steel & Copper (Wheels/Coils) |
| 4 | Battery Pack | 1 | 260 | 260 | Li-Ion 18650 Cells / FR-4 / Al Bracket |
| 5 | C&DH board | 1 | 85 | 85 | FR-4 PCB / Copper / Silicon ICs |
| 6 | Comm board | 1 | 95 | 95 | FR-4 PCB / Aluminum RF Shield |
| 7 | EPS Board | 1 | 120 | 120 | FR-4 PCB / Copper / Power Inductors |
| 8 | Solar panel 3U | 4 | 140 | 560 | FR-4 / Aluminum Substrate + GaAs Cells |
| | **Total** | **11** | — | **2,820 g** | **2.82 kg** |

* **SI Moments of Inertia (at CG):** $I_{xx} = 0.02520$, $I_{yy} = 0.00509$, $I_{zz} = 0.02503\text{ kg}\cdot\text{m}^2$
* **2D Engineering Drawings (DWG. NO. `CUBESAT-001`, Rev A):** Full orthographic envelope views and ballooned exploded BOM available in [`Master Cubesat Engineering Drawing (with BOM).pdf`](/Cubesat-conceptual-design/assets/Master%20Cubesat%20Engineering%20Drawing%20%28with%20BOM%29.pdf).

---

## Structural Verification (Ansys Workbench)
Finite Element Analysis was performed in **Ansys Mechanical (Student)** on the 6061-T6 chassis (`35,961` nodes, `2.5 mm` mesh) with the `2.52 kg` internal stack and solar panels modeled as a deformable **Point Mass** scoped to the 8 M3 mounting holes.

* **Modal Analysis:** Verified fundamental frequency well above the `100 Hz` launch vehicle threshold under dispenser rail constraints.
* **15G Quasi-Static Launch Load:** Applied `147.15 m/s²` longitudinal acceleration toward the fixed `-Z` dispenser feet. Peak von Mises stress reached **`5.56 MPa`** (`1.73 MPa` average), yielding a **Factor of Safety of ~50** and a maximum total deformation of **`0.0378 mm`**.

| 15G Equivalent (von Mises) Stress | 15G Total Deformation |
| :---: | :---: |
| ![Stress](/Cubesat-conceptual-design/assets/Cubesat%20frame%20FEA%20screenshots/Equivalent%20stress%20%28auto-scale%29.png) | ![Deformation](/Cubesat-conceptual-design/assets/Cubesat%20frame%20FEA%20screenshots/Total%20deformation%20%28auto-scale%29.png) |

---

## Subsystem Budgets (Python)
The script [`scripts/cubesat_budgets.py`](/Cubesat-conceptual-design/scripts/cubesat_budgets.py) uses the CAD-verified inertia tensor and solar array geometry to size:
1. **ADCS:** Bang-bang pitch slew (`30°` in `30 s` $\rightarrow 0.059\text{ mN}\cdot\text{m}$ torque, $0.88\text{ mN}\cdot\text{m}\cdot\text{s}$ peak momentum) and LEO gravity-gradient disturbance torque.
2. **Power & Battery:** Orbit-average solar generation vs. subsystem duty cycles and eclipse Depth of Discharge (DoD).
3. **RF Link Budget:** S-band (`2.2 GHz`, `1 Mbps`) downlink $E_b/N_0$ margin vs. ground station elevation angle.

![Subsystem Budgets](/Cubesat-conceptual-design/assets/Python_Cubesate_Budget.png)

### Running the Budget Script
```bash
pip install numpy matplotlib
python scripts/cubesat_budgets.py

