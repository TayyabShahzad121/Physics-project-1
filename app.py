import pandas as pd
import streamlit as st

import calcs
import designer as D

st.set_page_config(page_title="Physics and Circuit Toolkit", page_icon="⚡", layout="wide")


def fmt(v):
    if isinstance(v, (int, float)):
        if v == 0:
            return "0"
        if abs(v) >= 1e6 or abs(v) < 1e-3:
            return f"{v:.4e}"
        return f"{v:.6g}"
    return str(v)


def show(d):
    df = pd.DataFrame({"Quantity": list(d.keys()), "Value": [fmt(v) for v in d.values()]})
    st.table(df.set_index("Quantity"))


def num(label, value, key, container=st, **kw):
    return container.number_input(label, value=float(value), format="%g", key=key, **kw)


# ------------------------------------------------------------------ designer
def page_designer():
    st.header("Design assistant")
    st.caption("Say what you want to make. The app works out wire, coil size, battery and parts.")
    goal = st.selectbox("I want to...", [
        "Produce a magnetic field (electromagnet or solenoid)",
        "Power a load from batteries",
        "Make a heater from resistance wire",
        "Get an exact resistance from standard resistors",
        "Deflect a compass with a straight wire",
    ])

    if goal.startswith("Produce"):
        a, b = st.columns(2)
        B = num("Target field at the centre (mT)", 5.0, "em_B", a, min_value=0.001)
        L = num("Coil length (mm)", 100.0, "em_L", a, min_value=1.0)
        r = num("Inner (bore) radius (mm)", 15.0, "em_r", a, min_value=0.5)
        mu = num("Core relative permeability (1 = air core)", 1.0, "em_mu", b, min_value=1.0)
        layers = b.slider("Maximum winding layers", 1, 10, 4)
        jmax = num("Max current density (A/mm²)", 3.0, "em_j", b, min_value=0.1)
        c, d = st.columns(2)
        duty = c.slider("Time switched on (%)", 5, 100, 100) / 100
        hours = num("Battery life needed (h, 0 = ignore)", 0.0, "em_h", d, min_value=0.0)
        mat = c.selectbox("Wire material", ["Copper", "Aluminium"])
        prefer = d.selectbox("Optimise for", ["Lowest power use", "Fewest batteries", "Least copper wire", "Longest battery life", "Coolest coil"])
        if mu > 1:
            st.info("For an iron nail or rod in a short coil, use an effective permeability of roughly 20 to 100, not the datasheet value of the metal.")

        if st.button("Design it", type="primary"):
            cands, min_j = D.design_electromagnet(B / 1000, L / 1000, r / 1000, mu, layers, jmax, duty, hours, calcs.RHO[mat], prefer)
            if not cands:
                st.error(f"No design fits. The lowest current density found was {min_j:.1f} A/mm², above your limit of {jmax:g}. "
                         "Try more layers, a longer or wider coil, a lower field, or a core with higher permeability.")
                return
            best = cands[0]
            pk = best["pack"]
            st.subheader("Recommended design")
            m = st.columns(4)
            m[0].metric("Wire", f"AWG {best['awg']}", f"{best['d_mm']:.3f} mm", delta_color="off")
            m[1].metric("Turns", f"{best['N']}", f"{best['layers']} layer(s) x {best['tpl']}", delta_color="off")
            m[2].metric("Wire length", f"{best['wire_m']:.1f} m", f"{best['mass_g']:.0f} g", delta_color="off")
            m[3].metric("Coil radius", f"{best['r_mean_mm']:.1f} mm mean", f"outer {best['r_out_mm']:.1f} mm", delta_color="off")
            m = st.columns(4)
            m[0].metric("Current", f"{best['I']:.3f} A")
            m[1].metric("Coil resistance", f"{best['R']:.2f} Ω")
            m[2].metric("Coil heat", f"{best['P_coil']:.2f} W", f"about +{best['dT']:.0f} °C average-equivalent", delta_color="off")
            m[3].metric("Current density", f"{best['J']:.2f} A/mm²")
            if best["hot"]:
                st.warning("This coil would run hot. Pulse it, add layers, or use thicker wire.")
            if mu > 1 and B > 1500:
                st.warning("Above about 1.5 T an iron core saturates, so the real field will be lower.")

            st.subheader("Parts list")
            rs = pk["r_series"]
            lines = [
                f"Coil former: non-magnetic tube, inside diameter {2 * r:.1f} mm, winding length {L:g} mm"
                + (", with an iron core rod" if mu > 1 else ""),
                f"Enamelled {mat.lower()} wire AWG {best['awg']} ({best['d_mm']:.3f} mm), {best['wire_m']:.1f} m, about {best['mass_g']:.0f} g",
                f"Battery: {pk['s']} series x {pk['p']} parallel = {pk['cells']} x {pk['cell']}, "
                f"about {pk['v_loaded']:.1f} V under load, roughly {pk['hours']:.1f} h at your duty cycle",
            ]
            if rs > 0.05:
                lines.append(f"Series resistor: {rs:.2f} Ω, at least {max(2 * pk['p_rs'], 0.25):.1f} W (it burns {pk['p_rs']:.2f} W)")
            else:
                lines.append("No series resistor needed, the coil sets the current by itself")
            lines += [
                f"Switch rated at least {2 * best['I']:.1f} A",
                f"Fuse around {1.5 * best['I']:.1f} A",
                "Flyback diode across the coil (for example 1N4007, or a Schottky for higher current), cathode to the positive side",
                f"Coil inductance about {best['L_mH']:.2f} mH, so the field settles in about {3 * best['tau_ms']:.1f} ms",
            ]
            if "Li-ion" in pk["cell"]:
                lines.append("Li-ion cells need a protection board (BMS) and a proper charger")
            st.markdown("\n".join(f"- {x}" for x in lines))

            st.subheader("Other options")
            rows = [{"AWG": c["awg"], "Layers": c["layers"], "Turns": c["N"], "Wire (m)": round(c["wire_m"], 1),
                     "Current (A)": round(c["I"], 3), "Coil (Ω)": round(c["R"], 2), "Heat (W)": round(c["P_coil"], 2),
                     "Battery": f"{c['pack']['cells']} x {c['pack']['cell'].split(' (')[0]}", "Hours": round(c["pack"]["hours"], 1),
                     "Hot?": "yes" if c["hot"] else ""} for c in cands[:10]]
            st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
            st.caption("The field uses the long-solenoid formula with an end correction. Expect real results within 10 to 20 percent, so test and trim.")

    elif goal.startswith("Power"):
        a, b, c = st.columns(3)
        V = num("Load voltage (V)", 12.0, "bl_V", a, min_value=0.1)
        I = num("Load current (A)", 1.5, "bl_I", b, min_value=0.001)
        h = num("Hours needed", 2.0, "bl_h", c, min_value=0.0)
        if st.button("Find a battery pack", type="primary"):
            opts = D.plan_battery(V, I, h)
            if not opts:
                st.error("None of the built-in cell types can do this. Use a bigger battery or split the load.")
                return
            st.dataframe(pd.DataFrame([{"Cell": o["cell"], "Series": o["s"], "Parallel": o["p"], "Total cells": o["cells"],
                                        "Loaded voltage (V)": round(o["v_loaded"], 2), "Runtime (h)": round(o["hours"], 1)} for o in opts]),
                         hide_index=True, width="stretch")
            st.write(f"Fuse about {1.5 * I:.1f} A, switch rated at least {2 * I:.1f} A. Runtime assumes 80 percent of rated capacity is usable.")

    elif goal.startswith("Make a heater"):
        a, b = st.columns(2)
        mat = a.selectbox("Wire", ["Nichrome", "Constantan"])
        V = num("Supply voltage (V)", 12.0, "hw_V", a, min_value=0.1)
        P = num("Heat wanted (W)", 18.0, "hw_P", b, min_value=0.1)
        d = num("Wire diameter (mm)", 0.4, "hw_d", b, min_value=0.05)
        rr = num("Winding rod radius (mm)", 5.0, "hw_r", a, min_value=0.5)
        if st.button("Calculate", type="primary"):
            h = D.heater_wire(V, P, calcs.RHO[mat], d, rr)
            show({"Resistance needed (Ω)": h["R"], "Current (A)": h["I"], "Wire length (m)": h["L"],
                  "Turns on the rod": h["N"], "Current density (A/mm²)": h["J"], "Surface loading (W/cm²)": h["loading"], "Wire mass (g)": h["mass_g"]})
            if h["loading"] > 10:
                st.warning("Surface loading is high for open air. Use thicker or longer wire at a higher voltage.")

    elif goal.startswith("Get an exact"):
        t = num("Target resistance (Ω)", 1234.0, "rn_t", st, min_value=0.1)
        if st.button("Search E12 combinations", type="primary"):
            st.dataframe(pd.DataFrame([{"Build it with": d, "Result (Ω)": round(v, 3), "Error (%)": round(e, 3)} for d, v, e in D.resistor_network(t)]),
                         hide_index=True, width="stretch")

    else:
        mode = st.radio("I know...", ["The deflection I want", "The current I have"], horizontal=True)
        a, b = st.columns(2)
        d = num("Compass distance from wire (mm)", 20.0, "cp_d", a, min_value=1.0) / 1000
        N = num("Times the wire passes the compass", 1.0, "cp_N", a, min_value=1.0)
        Be = num("Earth horizontal field (µT)", 30.0, "cp_B", b, min_value=1.0)
        if mode.startswith("The deflection"):
            th = num("Deflection (°)", 45.0, "cp_th", b, min_value=1.0, max_value=89.0)
            V = num("Supply voltage (V)", 12.0, "cp_V", a, min_value=0.1)
            if st.button("Calculate", type="primary"):
                I = D.compass_current(th, d, N, Be)
                show({"Current needed (A)": I, "Total circuit resistance for that current (Ω)": V / I, "Power (W)": V * I})
        else:
            I = num("Current (A)", 1.5, "cp_I", b, min_value=0.0)
            if st.button("Calculate", type="primary"):
                Bw, ang = D.compass_angle(I, d, N, Be)
                show({"Wire field at compass (µT)": Bw, "Deflection (°)": ang})


# ------------------------------------------------------------------- library
def page_library():
    st.header(f"Calculator library ({len(calcs.CALCS)} calculations)")
    q = st.text_input("Search (for example: magnetic, battery, coil, wire)").strip().lower()
    cats = ["All"] + list(dict.fromkeys(c["cat"] for c in calcs.CALCS))
    cat = st.selectbox("Category", cats)
    pool = [c for c in calcs.CALCS if (cat == "All" or c["cat"] == cat) and (q in (c["name"] + c["cat"]).lower())]
    if not pool:
        st.info("Nothing matches.")
        return
    name = st.selectbox("Calculation", [c["name"] for c in pool])
    c = next(x for x in pool if x["name"] == name)
    if c["note"]:
        st.caption(c["note"])
    vals = {}
    cols = st.columns(2)
    for i, inp in enumerate(c["inputs"]):
        key, label, default = inp[:3]
        box = cols[i % 2]
        k = f"{name}:{key}"
        if len(inp) == 4:
            vals[key] = box.selectbox(label, inp[3], index=inp[3].index(default), key=k)
        elif isinstance(default, str):
            vals[key] = box.text_input(label, default, key=k)
        else:
            vals[key] = box.number_input(label, value=float(default), format="%g", key=k)
    try:
        show(c["fn"](**vals))
    except Exception as e:
        st.error(f"Could not calculate: {e}. Check for zeros or empty fields.")


page = st.sidebar.radio("Mode", ["Design assistant", "Calculator library"])
st.sidebar.caption("Results are for learning and prototyping. Check current and heat limits before you build anything.")
if page == "Design assistant":
    page_designer()
else:
    page_library()
