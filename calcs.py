"""About 100 physics and circuit calculations. No Streamlit needed here,
so you can test everything from a plain Python shell."""
import math

MU0 = 4e-7 * math.pi
E_CHARGE = 1.602176634e-19
M_E = 9.1093837e-31
EPS0 = 8.8541878128e-12
K_COUL = 8.9875517923e9

RHO = {  # resistivity in ohm-metre at about 20 C
    "Copper": 1.68e-8, "Aluminium": 2.82e-8, "Silver": 1.59e-8,
    "Gold": 2.44e-8, "Iron": 9.7e-8, "Tungsten": 5.6e-8,
    "Constantan": 4.9e-7, "Nichrome": 1.10e-6,
}
MATERIALS = list(RHO)
E12 = [1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2, 10.0]

CALCS = []


def calc(cat, name, inputs, note=""):
    """Register a calculation. inputs = [(key, label, default[, options])]."""
    def deco(fn):
        CALCS.append(dict(cat=cat, name=name, inputs=inputs, fn=fn, note=note))
        return fn
    return deco


def nums(s):
    return [float(x) for x in str(s).replace(";", ",").split(",") if x.strip()]


def area_mm(d_mm):
    return math.pi * (d_mm * 1e-3 / 2) ** 2


def e12_up(r):
    dec = 10 ** math.floor(math.log10(r))
    for v in E12:
        if v * dec >= r * 0.9999:
            return v * dec
    return 10 * dec


# ---------------------------------------------------------------- Ohm & power
C = "Ohm's law and power"

@calc(C, "Voltage from current and resistance", [("I", "Current (A)", 1.5), ("R", "Resistance (Ω)", 8.0)])
def _(I, R): return {"Voltage (V)": I * R, "Power (W)": I * I * R}

@calc(C, "Current from voltage and resistance", [("V", "Voltage (V)", 12.0), ("R", "Resistance (Ω)", 8.0)])
def _(V, R): return {"Current (A)": V / R, "Power (W)": V * V / R}

@calc(C, "Resistance from voltage and current", [("V", "Voltage (V)", 12.0), ("I", "Current (A)", 1.5)])
def _(V, I): return {"Resistance (Ω)": V / I, "Power (W)": V * I}

@calc(C, "Power from V and I", [("V", "Voltage (V)", 12.0), ("I", "Current (A)", 1.5)])
def _(V, I): return {"Power (W)": V * I, "Energy per hour (Wh)": V * I, "Equivalent R (Ω)": V / I}

@calc(C, "Power from I and R", [("I", "Current (A)", 1.5), ("R", "Resistance (Ω)", 8.0)])
def _(I, R): return {"Power (W)": I * I * R, "Voltage (V)": I * R}

@calc(C, "Power from V and R", [("V", "Voltage (V)", 12.0), ("R", "Resistance (Ω)", 8.0)])
def _(V, R): return {"Power (W)": V * V / R, "Current (A)": V / R}

@calc(C, "Electricity cost", [("P", "Power (W)", 18.0), ("h", "Hours per day", 5.0), ("rate", "Price per kWh", 50.0), ("days", "Days", 30.0)])
def _(P, h, rate, days):
    kwh = P * h * days / 1000
    return {"Energy (kWh)": kwh, "Cost": kwh * rate}

@calc(C, "Efficiency and loss", [("Pin", "Input power (W)", 18.0), ("Pout", "Output power (W)", 16.0)])
def _(Pin, Pout): return {"Efficiency (%)": 100 * Pout / Pin, "Loss (W)": Pin - Pout}

@calc(C, "Charge and electron count", [("I", "Current (A)", 1.5), ("t", "Time (s)", 60.0)])
def _(I, t): return {"Charge (C)": I * t, "Electrons moved": I * t / E_CHARGE}

@calc(C, "Energy delivered by a source", [("V", "Voltage (V)", 12.0), ("I", "Current (A)", 1.5), ("t", "Time (s)", 3600.0)])
def _(V, I, t): return {"Energy (J)": V * I * t, "Energy (Wh)": V * I * t / 3600}

# ------------------------------------------------------------------ Resistors
C = "Resistors"

@calc(C, "Series resistors", [("rs", "Resistors (Ω), comma separated", "2,4,2")])
def _(rs): return {"Total (Ω)": sum(nums(rs))}

@calc(C, "Parallel resistors", [("rs", "Resistors (Ω), comma separated", "6,3")])
def _(rs): return {"Total (Ω)": 1 / sum(1 / r for r in nums(rs))}

@calc(C, "Two resistors in parallel with a supply", [("R1", "R1 (Ω)", 6.0), ("R2", "R2 (Ω)", 3.0), ("V", "Voltage across them (V)", 3.0)])
def _(R1, R2, V):
    return {"Equivalent (Ω)": R1 * R2 / (R1 + R2), "I1 (A)": V / R1, "I2 (A)": V / R2, "Total current (A)": V / R1 + V / R2}

@calc(C, "Resistance of a wire", [("m", "Material", "Copper", MATERIALS), ("L", "Length (m)", 10.0), ("d", "Diameter (mm)", 0.5)])
def _(m, L, d): return {"Resistance (Ω)": RHO[m] * L / area_mm(d)}

@calc(C, "Wire length for a target resistance", [("m", "Material", "Nichrome", MATERIALS), ("R", "Target resistance (Ω)", 10.0), ("d", "Diameter (mm)", 0.4)])
def _(m, R, d): return {"Length (m)": R * area_mm(d) / RHO[m]}

@calc(C, "Voltage divider", [("Vin", "Input (V)", 12.0), ("R1", "R1 top (Ω)", 6000.0), ("R2", "R2 bottom (Ω)", 3000.0)])
def _(Vin, R1, R2): return {"Output (V)": Vin * R2 / (R1 + R2), "Current (A)": Vin / (R1 + R2)}

@calc(C, "Current divider", [("I", "Total current (A)", 1.5), ("R1", "R1 (Ω)", 6.0), ("R2", "R2 (Ω)", 3.0)])
def _(I, R1, R2): return {"I1 (A)": I * R2 / (R1 + R2), "I2 (A)": I * R1 / (R1 + R2)}

@calc(C, "Resistance change with temperature", [("R0", "Resistance at T0 (Ω)", 10.0), ("a", "Temp. coefficient (1/°C)", 0.00393), ("T0", "T0 (°C)", 20.0), ("T", "T (°C)", 80.0)])
def _(R0, a, T0, T): return {"R at T (Ω)": R0 * (1 + a * (T - T0))}

@calc(C, "LED series resistor", [("Vs", "Supply (V)", 9.0), ("Vf", "LED forward voltage (V)", 2.0), ("I", "LED current (mA)", 15.0)])
def _(Vs, Vf, I):
    R = (Vs - Vf) / (I / 1000)
    return {"Resistor (Ω)": R, "Nearest E12 above (Ω)": e12_up(R), "Resistor power (W)": (I / 1000) ** 2 * R}

@calc(C, "Wheatstone bridge balance", [("R1", "R1 (Ω)", 100.0), ("R2", "R2 (Ω)", 200.0), ("R3", "R3 (Ω)", 300.0)])
def _(R1, R2, R3): return {"R4 for balance (Ω)": R2 * R3 / R1}

# --------------------------------------------------------- Demonstrator board
C = "Demonstrator board (KVL / KCL)"

@calc(C, "Full board check (parallel pair + series pair)",
      [("V", "Cell voltage (V)", 12.0), ("R1", "R1 (Ω)", 6.0), ("R2", "R2 (Ω)", 3.0), ("R3", "R3 (Ω)", 2.0), ("R4", "R4 (Ω)", 4.0)],
      "Matches the cardboard board: R1 and R2 in parallel, R3 and R4 in series with them.")
def _(V, R1, R2, R3, R4):
    Rp = R1 * R2 / (R1 + R2)
    Rt = Rp + R3 + R4
    I = V / Rt
    Vp = I * Rp
    I1, I2 = Vp / R1, Vp / R2
    V3, V4 = I * R3, I * R4
    Pout = I1 ** 2 * R1 + I2 ** 2 * R2 + I * I * R3 + I * I * R4
    return {"Parallel pair (Ω)": Rp, "Total resistance (Ω)": Rt, "Main current (A)": I,
            "Voltage across parallel pair (V)": Vp, "I1 (A)": I1, "I2 (A)": I2,
            "V across R3 (V)": V3, "V across R4 (V)": V4,
            "KVL sum of drops (V)": Vp + V3 + V4, "KCL I1 + I2 (A)": I1 + I2,
            "Power in (W)": V * I, "Power out as heat (W)": Pout}

@calc(C, "KVL for a series chain", [("V", "Supply (V)", 12.0), ("rs", "Resistors (Ω)", "2,4,2")])
def _(V, rs):
    r = nums(rs); I = V / sum(r)
    out = {"Current (A)": I}
    for i, x in enumerate(r, 1):
        out[f"Drop across R{i} (V)"] = I * x
    out["Sum of drops (V)"] = I * sum(r)
    return out

@calc(C, "KCL for parallel branches", [("V", "Supply (V)", 3.0), ("rs", "Branch resistors (Ω)", "6,3")])
def _(V, rs):
    r = nums(rs)
    out = {f"Branch {i} current (A)": V / x for i, x in enumerate(r, 1)}
    out["Total current (A)"] = sum(V / x for x in r)
    return out

@calc(C, "Maximum power transfer", [("Vs", "Source EMF (V)", 12.0), ("Ri", "Source internal resistance (Ω)", 2.0)])
def _(Vs, Ri): return {"Best load (Ω)": Ri, "Max power in load (W)": Vs ** 2 / (4 * Ri), "Efficiency at that point (%)": 50.0}

@calc(C, "Power in each resistor of a series chain", [("I", "Current (A)", 1.5), ("rs", "Resistors (Ω)", "2,4,2")])
def _(I, rs):
    r = nums(rs)
    out = {f"P in R{i} (W)": I * I * x for i, x in enumerate(r, 1)}
    out["Total (W)"] = I * I * sum(r)
    return out

# ------------------------------------------------------------------ Batteries
C = "Batteries"

@calc(C, "Battery runtime", [("mah", "Capacity (mAh)", 2400.0), ("I", "Load current (A)", 0.5), ("u", "Usable fraction", 0.8)])
def _(mah, I, u): return {"Runtime (h)": mah * u / (I * 1000)}

@calc(C, "Cells in series for a voltage", [("Vt", "Target voltage (V)", 12.0), ("Vc", "Cell voltage (V)", 1.5)])
def _(Vt, Vc): return {"Cells in series": math.ceil(Vt / Vc - 1e-9)}

@calc(C, "Cells in parallel for a current", [("I", "Load current (A)", 3.0), ("Ic", "Max current per cell (A)", 1.0)])
def _(I, Ic): return {"Cells in parallel": math.ceil(I / Ic - 1e-9)}

@calc(C, "Pack energy", [("V", "Pack voltage (V)", 12.0), ("mah", "Pack capacity (mAh)", 2400.0)])
def _(V, mah): return {"Energy (Wh)": V * mah / 1000, "Energy (kJ)": V * mah * 3.6 / 1000}

@calc(C, "Terminal voltage with internal resistance", [("E", "EMF (V)", 12.0), ("r", "Internal resistance (Ω)", 0.5), ("I", "Current (A)", 1.5)])
def _(E, r, I): return {"Terminal voltage (V)": E - I * r, "Lost in battery (W)": I * I * r}

@calc(C, "Battery pack for a load", [("V", "Load voltage (V)", 12.0), ("I", "Load current (A)", 1.5), ("h", "Hours wanted", 2.0), ("Vc", "Cell voltage (V)", 1.5), ("mah", "Cell capacity (mAh)", 2400.0), ("Imax", "Max current per cell (A)", 1.0)])
def _(V, I, h, Vc, mah, Imax):
    s = math.ceil(V / Vc - 1e-9)
    p = max(math.ceil(I / Imax - 1e-9), math.ceil(I * h * 1000 / (mah * 0.8) - 1e-9))
    return {"Series": s, "Parallel": p, "Total cells": s * p}

@calc(C, "C-rate", [("I", "Current (A)", 1.5), ("mah", "Capacity (mAh)", 2400.0)])
def _(I, mah): return {"C-rate": I * 1000 / mah}

@calc(C, "Charging time", [("mah", "Capacity (mAh)", 2400.0), ("Ic", "Charge current (mA)", 500.0), ("eff", "Charge efficiency", 0.85)])
def _(mah, Ic, eff): return {"Charge time (h)": mah / (Ic * eff)}

@calc(C, "Short-circuit current", [("E", "EMF (V)", 12.0), ("r", "Internal resistance (Ω)", 0.5), ("Rw", "Wire resistance (Ω)", 0.05)])
def _(E, r, Rw): return {"Short-circuit current (A)": E / (r + Rw)}

@calc(C, "Wh and mAh conversion", [("Wh", "Energy (Wh)", 17.0), ("V", "Voltage (V)", 3.7)])
def _(Wh, V): return {"Capacity (mAh)": Wh / V * 1000}

# ------------------------------------------------------------------- Magnetism
C = "Magnetism and electromagnets"

@calc(C, "Field of a straight wire", [("I", "Current (A)", 1.5), ("r", "Distance (m)", 0.02)])
def _(I, r): B = MU0 * I / (2 * math.pi * r); return {"B (T)": B, "B (µT)": B * 1e6}

@calc(C, "Current for a field near a straight wire", [("B", "Field (µT)", 30.0), ("r", "Distance (m)", 0.02)])
def _(B, r): return {"Current (A)": B * 1e-6 * 2 * math.pi * r / MU0}

@calc(C, "Field at the centre of one loop", [("I", "Current (A)", 1.5), ("R", "Radius (m)", 0.05)])
def _(I, R): B = MU0 * I / (2 * R); return {"B (T)": B, "B (µT)": B * 1e6}

@calc(C, "Field at the centre of a flat coil", [("N", "Turns", 8.0), ("I", "Current (A)", 1.5), ("R", "Radius (m)", 0.03)])
def _(N, I, R): B = MU0 * N * I / (2 * R); return {"B (T)": B, "B (mT)": B * 1e3}

@calc(C, "Long solenoid field", [("N", "Turns", 400.0), ("L", "Length (m)", 0.1), ("I", "Current (A)", 1.5), ("mu", "Core relative permeability", 1.0)])
def _(N, L, I, mu): B = MU0 * mu * N / L * I; return {"Turns per metre": N / L, "B (T)": B, "B (mT)": B * 1e3}

@calc(C, "Turns needed for a solenoid field", [("B", "Field (mT)", 5.0), ("L", "Length (m)", 0.1), ("I", "Current (A)", 1.5), ("mu", "Core relative permeability", 1.0)])
def _(B, L, I, mu): return {"Turns": B * 1e-3 * L / (MU0 * mu * I)}

@calc(C, "Current needed for a solenoid field", [("B", "Field (mT)", 5.0), ("N", "Turns", 400.0), ("L", "Length (m)", 0.1), ("mu", "Core relative permeability", 1.0)])
def _(B, N, L, mu): return {"Current (A)": B * 1e-3 * L / (MU0 * mu * N)}

@calc(C, "Toroid field", [("N", "Turns", 500.0), ("I", "Current (A)", 1.0), ("r", "Mean radius (m)", 0.05), ("mu", "Core relative permeability", 1.0)])
def _(N, I, r, mu): return {"B (T)": MU0 * mu * N * I / (2 * math.pi * r)}

@calc(C, "Force on a wire in a field", [("B", "Field (T)", 0.1), ("I", "Current (A)", 1.5), ("L", "Wire length in field (m)", 0.1), ("th", "Angle to field (°)", 90.0)])
def _(B, I, L, th): return {"Force (N)": B * I * L * math.sin(math.radians(th))}

@calc(C, "Force between parallel wires", [("I1", "Current 1 (A)", 1.5), ("I2", "Current 2 (A)", 1.5), ("d", "Separation (m)", 0.01), ("L", "Length (m)", 1.0)])
def _(I1, I2, d, L): f = MU0 * I1 * I2 / (2 * math.pi * d); return {"Force per metre (N/m)": f, "Total force (N)": f * L}

@calc(C, "Magnetic flux", [("B", "Field (T)", 0.01), ("A", "Area (m²)", 0.002), ("th", "Angle from the normal (°)", 0.0)])
def _(B, A, th): return {"Flux (Wb)": B * A * math.cos(math.radians(th))}

@calc(C, "Induced EMF (Faraday)", [("N", "Turns", 100.0), ("dPhi", "Change in flux (Wb)", 0.001), ("dt", "Time (s)", 0.1)])
def _(N, dPhi, dt): return {"EMF (V)": N * dPhi / dt}

@calc(C, "Motional EMF", [("B", "Field (T)", 0.5), ("L", "Rod length (m)", 0.2), ("v", "Speed (m/s)", 3.0)])
def _(B, L, v): return {"EMF (V)": B * L * v}

@calc(C, "Solenoid inductance", [("N", "Turns", 400.0), ("r", "Radius (m)", 0.015), ("L", "Length (m)", 0.1), ("mu", "Core relative permeability", 1.0)])
def _(N, r, L, mu): return {"Inductance (H)": MU0 * mu * N * N * math.pi * r * r / L, "Inductance (mH)": MU0 * mu * N * N * math.pi * r * r / L * 1e3}

@calc(C, "Energy stored in an inductor", [("L", "Inductance (H)", 0.01), ("I", "Current (A)", 1.5)])
def _(L, I): return {"Energy (J)": 0.5 * L * I * I}

@calc(C, "Force on a moving charge", [("q", "Charge (multiples of e)", 1.0), ("v", "Speed (m/s)", 1e6), ("B", "Field (T)", 0.001), ("th", "Angle (°)", 90.0)])
def _(q, v, B, th): return {"Force (N)": q * E_CHARGE * v * B * math.sin(math.radians(th))}

@calc(C, "Circular path of a charge", [("m", "Mass (kg)", M_E), ("q", "Charge (multiples of e)", 1.0), ("v", "Speed (m/s)", 1e6), ("B", "Field (T)", 0.001)])
def _(m, q, v, B):
    r = m * v / (q * E_CHARGE * B)
    return {"Radius (m)": r, "Period (s)": 2 * math.pi * m / (q * E_CHARGE * B)}

@calc(C, "Mutual inductance", [("k", "Coupling (0 to 1)", 0.8), ("L1", "L1 (H)", 0.01), ("L2", "L2 (H)", 0.02)])
def _(k, L1, L2): return {"M (H)": k * math.sqrt(L1 * L2)}

@calc(C, "Magnetic energy density", [("B", "Field (T)", 0.1), ("mu", "Relative permeability", 1.0)])
def _(B, mu): return {"Energy density (J/m³)": B * B / (2 * MU0 * mu)}

@calc(C, "Compass deflection near a wire", [("I", "Current (A)", 1.5), ("d", "Compass distance (m)", 0.02), ("N", "Wire passes N times", 1.0), ("Be", "Earth horizontal field (µT)", 30.0)],
      "Earth's horizontal field depends on where you are. 30 µT is a rough default.")
def _(I, d, N, Be):
    Bw = MU0 * N * I / (2 * math.pi * d) * 1e6
    return {"Wire field (µT)": Bw, "Deflection (°)": math.degrees(math.atan(Bw / Be))}

@calc(C, "Helmholtz pair field", [("N", "Turns per coil", 50.0), ("R", "Coil radius (m)", 0.1), ("I", "Current (A)", 1.5)])
def _(N, R, I): B = (4 / 5) ** 1.5 * MU0 * N * I / R; return {"B at centre (T)": B, "B (mT)": B * 1e3}

@calc(C, "Magnetic moment of a coil", [("N", "Turns", 100.0), ("I", "Current (A)", 1.5), ("r", "Radius (m)", 0.03)])
def _(N, I, r): return {"Moment (A·m²)": N * I * math.pi * r * r}

@calc(C, "Torque on a coil", [("N", "Turns", 100.0), ("I", "Current (A)", 1.5), ("r", "Radius (m)", 0.03), ("B", "Field (T)", 0.1), ("th", "Angle (°)", 90.0)])
def _(N, I, r, B, th): return {"Torque (N·m)": N * I * math.pi * r * r * B * math.sin(math.radians(th))}

@calc(C, "Electromagnet pull force", [("B", "Gap field (T)", 0.5), ("A", "Pole area (cm²)", 4.0)])
def _(B, A): F = B * B * A * 1e-4 / (2 * MU0); return {"Force (N)": F, "Equivalent lift (kg)": F / 9.81}

@calc(C, "Current for a compass deflection angle", [("th", "Deflection (°)", 45.0), ("d", "Compass distance (m)", 0.02), ("N", "Wire passes N times", 1.0), ("Be", "Earth horizontal field (µT)", 30.0)])
def _(th, d, N, Be): return {"Current (A)": math.tan(math.radians(th)) * Be * 1e-6 * 2 * math.pi * d / (MU0 * N)}

# ------------------------------------------------------------- Conduction, wire
C = "Conduction and wire"

@calc(C, "Electron drift velocity", [("I", "Current (A)", 1.5), ("n", "Carrier density (1/m³)", 8.5e28), ("d", "Wire diameter (mm)", 0.8)])
def _(I, n, d): v = I / (n * E_CHARGE * area_mm(d)); return {"Drift velocity (m/s)": v, "Drift velocity (mm/s)": v * 1e3}

@calc(C, "Current density", [("I", "Current (A)", 1.5), ("d", "Wire diameter (mm)", 0.8)])
def _(I, d): return {"J (A/mm²)": I / area_mm(d), "J (A/m²)": I / (area_mm(d) * 1e-6)}

@calc(C, "Electrons passing per second", [("I", "Current (A)", 1.5)])
def _(I): return {"Electrons per second": I / E_CHARGE}

@calc(C, "Conductivity from relaxation time", [("n", "Carrier density (1/m³)", 8.5e28), ("tau", "Relaxation time (s)", 2.5e-14)])
def _(n, tau): s = n * E_CHARGE ** 2 * tau / M_E; return {"Conductivity (S/m)": s, "Resistivity (Ω·m)": 1 / s}

@calc(C, "Time for one electron to drift along the wire", [("L", "Wire length (m)", 1.0), ("v", "Drift velocity (mm/s)", 0.1)])
def _(L, v): t = L / (v * 1e-3); return {"Time (s)": t, "Time (h)": t / 3600}

@calc(C, "Wire length for a round coil", [("N", "Turns", 8.0), ("r", "Coil radius (mm)", 10.0), ("lead", "Extra lead wire (mm)", 100.0)])
def _(N, r, lead): return {"Wire length (m)": (N * 2 * math.pi * r + lead) / 1000}

@calc(C, "Wire length for a spiral coil with pitch", [("N", "Turns", 8.0), ("r", "Coil radius (mm)", 10.0), ("p", "Pitch per turn (mm)", 3.0)])
def _(N, r, p): return {"Wire length (m)": N * math.hypot(2 * math.pi * r, p) / 1000, "Coil length (mm)": N * p}

@calc(C, "AWG wire data", [("n", "AWG number", 22.0)])
def _(n):
    d = 0.127 * 92 ** ((36 - n) / 39)
    return {"Diameter (mm)": d, "Area (mm²)": area_mm(d), "Copper resistance (Ω/m)": RHO["Copper"] / (area_mm(d) * 1e-6), "Current at 3 A/mm² (A)": 3 * area_mm(d)}

@calc(C, "Heat lost in a wire", [("I", "Current (A)", 1.5), ("Rpm", "Resistance (Ω/m)", 0.05), ("L", "Length (m)", 10.0)])
def _(I, Rpm, L): return {"Power lost (W)": I * I * Rpm * L}

@calc(C, "Voltage drop on a cable run", [("m", "Material", "Copper", MATERIALS), ("I", "Current (A)", 1.5), ("L", "One-way length (m)", 5.0), ("d", "Diameter (mm)", 1.0)])
def _(m, I, L, d):
    R = RHO[m] * 2 * L / area_mm(d)
    return {"Loop resistance (Ω)": R, "Voltage drop (V)": I * R}

@calc(C, "Thinnest wire for a current", [("I", "Current (A)", 1.5), ("J", "Max current density (A/mm²)", 3.0)])
def _(I, J):
    A = I / J; d = math.sqrt(4 * A / math.pi)
    awg = math.floor(36 - 39 * math.log(d / 0.127) / math.log(92))
    return {"Area (mm²)": A, "Diameter (mm)": d, "Use AWG": awg}

# --------------------------------------------------------------------------- AC
C = "AC, RLC and filters"

@calc(C, "Inductive reactance", [("f", "Frequency (Hz)", 50.0), ("L", "Inductance (H)", 0.1)])
def _(f, L): return {"XL (Ω)": 2 * math.pi * f * L}

@calc(C, "Capacitive reactance", [("f", "Frequency (Hz)", 50.0), ("C", "Capacitance (F)", 1e-5)])
def _(f, C): return {"XC (Ω)": 1 / (2 * math.pi * f * C)}

@calc(C, "Series RLC circuit", [("R", "R (Ω)", 10.0), ("L", "L (H)", 0.1), ("C", "C (F)", 1e-4), ("f", "Frequency (Hz)", 50.0), ("V", "Supply RMS (V)", 12.0)])
def _(R, L, C, f, V):
    XL = 2 * math.pi * f * L; XC = 1 / (2 * math.pi * f * C)
    Z = math.hypot(R, XL - XC)
    return {"XL (Ω)": XL, "XC (Ω)": XC, "Impedance (Ω)": Z, "Current (A)": V / Z, "Phase angle (°)": math.degrees(math.atan2(XL - XC, R))}

@calc(C, "Resonance frequency and Q", [("L", "L (H)", 0.01), ("C", "C (F)", 1e-6), ("R", "R (Ω)", 5.0)])
def _(L, C, R): return {"f0 (Hz)": 1 / (2 * math.pi * math.sqrt(L * C)), "Q factor": math.sqrt(L / C) / R}

@calc(C, "Peak, RMS and peak-to-peak", [("Vp", "Peak voltage (V)", 325.0)])
def _(Vp): return {"RMS (V)": Vp / math.sqrt(2), "Peak-to-peak (V)": 2 * Vp, "Average of half cycle (V)": 2 * Vp / math.pi}

@calc(C, "AC power and power factor", [("V", "RMS voltage (V)", 230.0), ("I", "RMS current (A)", 2.0), ("pf", "Power factor", 0.8)])
def _(V, I, pf): S = V * I; return {"Apparent (VA)": S, "Real (W)": S * pf, "Reactive (VAR)": S * math.sqrt(1 - pf * pf)}

@calc(C, "RC charging", [("V", "Supply (V)", 12.0), ("R", "R (Ω)", 1000.0), ("C", "C (F)", 1e-3), ("t", "Time (s)", 1.0)])
def _(V, R, C, t): tau = R * C; return {"Time constant (s)": tau, "Capacitor voltage at t (V)": V * (1 - math.exp(-t / tau))}

@calc(C, "RL current rise", [("V", "Supply (V)", 12.0), ("R", "R (Ω)", 8.0), ("L", "L (H)", 0.05), ("t", "Time (s)", 0.01)])
def _(V, R, L, t): tau = L / R; return {"Time constant (s)": tau, "Current at t (A)": V / R * (1 - math.exp(-t / tau)), "Final current (A)": V / R}

@calc(C, "Energy in a capacitor", [("C", "C (F)", 1e-3), ("V", "V (V)", 12.0)])
def _(C, V): return {"Energy (J)": 0.5 * C * V * V, "Charge (C)": C * V}

@calc(C, "Parallel plate capacitor", [("A", "Plate area (cm²)", 100.0), ("d", "Gap (mm)", 1.0), ("er", "Dielectric constant", 1.0)])
def _(A, d, er): return {"Capacitance (F)": EPS0 * er * A * 1e-4 / (d * 1e-3), "Capacitance (pF)": EPS0 * er * A * 1e-4 / (d * 1e-3) * 1e12}

@calc(C, "Capacitors in series and parallel", [("cs", "Capacitors (µF), comma separated", "10,22,47")])
def _(cs):
    c = nums(cs); return {"Parallel (µF)": sum(c), "Series (µF)": 1 / sum(1 / x for x in c)}

@calc(C, "Transformer", [("Vp", "Primary (V)", 230.0), ("Np", "Primary turns", 1000.0), ("Ns", "Secondary turns", 52.0), ("Ip", "Primary current (A)", 0.1)])
def _(Vp, Np, Ns, Ip): return {"Secondary voltage (V)": Vp * Ns / Np, "Secondary current (A)": Ip * Np / Ns}

@calc(C, "RC filter cutoff", [("R", "R (Ω)", 1000.0), ("C", "C (F)", 1e-7)])
def _(R, C): return {"Cutoff (Hz)": 1 / (2 * math.pi * R * C)}

@calc(C, "Skin depth", [("m", "Material", "Copper", MATERIALS), ("f", "Frequency (Hz)", 1e6)])
def _(m, f): return {"Skin depth (mm)": math.sqrt(RHO[m] / (math.pi * f * MU0)) * 1e3}

# ---------------------------------------------------------------- Electrostatics
C = "Electrostatics"

@calc(C, "Coulomb force", [("q1", "Charge 1 (C)", 1e-6), ("q2", "Charge 2 (C)", 1e-6), ("r", "Distance (m)", 0.1)])
def _(q1, q2, r): return {"Force (N)": K_COUL * q1 * q2 / r ** 2}

@calc(C, "Electric field of a point charge", [("q", "Charge (C)", 1e-6), ("r", "Distance (m)", 0.1)])
def _(q, r): return {"E (N/C)": K_COUL * q / r ** 2}

@calc(C, "Potential of a point charge", [("q", "Charge (C)", 1e-6), ("r", "Distance (m)", 0.1)])
def _(q, r): return {"V (V)": K_COUL * q / r}

@calc(C, "Field between plates", [("V", "Voltage (V)", 12.0), ("d", "Gap (mm)", 2.0)])
def _(V, d): return {"E (V/m)": V / (d * 1e-3)}

@calc(C, "Charge on a capacitor", [("C", "C (F)", 1e-3), ("V", "V (V)", 12.0)])
def _(C, V): return {"Q (C)": C * V}

@calc(C, "Potential energy of two charges", [("q1", "Charge 1 (C)", 1e-6), ("q2", "Charge 2 (C)", 1e-6), ("r", "Distance (m)", 0.1)])
def _(q1, q2, r): return {"U (J)": K_COUL * q1 * q2 / r}

# ------------------------------------------------------------ Component sizing
C = "Component selection"

@calc(C, "Resistor power rating", [("I", "Current (A)", 1.5), ("R", "Resistance (Ω)", 4.0), ("margin", "Safety factor", 2.0)])
def _(I, R, margin): return {"Dissipation (W)": I * I * R, "Choose a rating of at least (W)": I * I * R * margin}

@calc(C, "Transistor base resistor", [("Ic", "Load current (A)", 0.5), ("hfe", "Gain hFE", 100.0), ("Vin", "Drive voltage (V)", 5.0), ("Vbe", "Vbe (V)", 0.7), ("od", "Overdrive factor", 3.0)])
def _(Ic, hfe, Vin, Vbe, od): Ib = od * Ic / hfe; return {"Base current (mA)": Ib * 1e3, "Base resistor (Ω)": (Vin - Vbe) / Ib}

@calc(C, "Junction temperature", [("Ta", "Ambient (°C)", 30.0), ("P", "Power (W)", 2.0), ("Rth", "Thermal resistance (°C/W)", 50.0)])
def _(Ta, P, Rth): return {"Junction temperature (°C)": Ta + P * Rth}

@calc(C, "Fuse rating", [("I", "Normal current (A)", 1.5), ("k", "Margin", 1.5)])
def _(I, k): return {"Fuse of at least (A)": I * k}

@calc(C, "PWM average voltage", [("V", "Supply (V)", 12.0), ("D", "Duty cycle (%)", 40.0)])
def _(V, D): return {"Average voltage (V)": V * D / 100}

@calc(C, "Buck converter duty", [("Vin", "Input (V)", 12.0), ("Vout", "Output (V)", 5.0)])
def _(Vin, Vout): return {"Duty (%)": 100 * Vout / Vin}

@calc(C, "Switch or relay rating", [("V", "Voltage (V)", 12.0), ("I", "Steady current (A)", 1.5), ("inrush", "Inrush factor", 2.0)],
      "Inductive loads like coils kick back when switched off, so add a diode across the coil.")
def _(V, I, inrush): return {"Contacts rated at least (A)": I * inrush, "Contacts rated at least (V)": V * 2}

@calc(C, "Wavelength", [("f", "Frequency (Hz)", 1e8)])
def _(f): return {"Wavelength (m)": 2.99792458e8 / f}

@calc(C, "Decibels", [("v1", "Output (V)", 5.0), ("v2", "Input (V)", 1.0)])
def _(v1, v2): return {"Gain (dB)": 20 * math.log10(v1 / v2)}

@calc(C, "Heater wire", [("m", "Material", "Nichrome", MATERIALS), ("V", "Voltage (V)", 12.0), ("P", "Power (W)", 18.0), ("d", "Diameter (mm)", 0.4)])
def _(m, V, P, d):
    R = V * V / P
    return {"Resistance needed (Ω)": R, "Current (A)": P / V, "Wire length (m)": R * area_mm(d) * 1e-6 / RHO[m]}

@calc(C, "Smoothing capacitor", [("I", "Load current (A)", 1.0), ("f", "Ripple frequency (Hz)", 100.0), ("dV", "Allowed ripple (V)", 0.5)])
def _(I, f, dV): return {"Capacitance (F)": I / (f * dV), "Capacitance (µF)": I / (f * dV) * 1e6}
