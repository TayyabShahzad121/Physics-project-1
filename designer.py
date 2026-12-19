"""Goal-based designers: the user says what they want, this works out the parts."""
import math
from calcs import MU0, RHO, E12

CU_DENSITY = 8960  # kg/m3

# Battery options. imax is a sensible continuous current per cell, not a datasheet peak.
CELLS = {
    "AA alkaline (1.5 V, 2400 mAh)":     dict(v=1.5, mah=2400,  imax=1.0, ri=0.15, max_s=8),
    "AA NiMH (1.2 V, 2000 mAh)":         dict(v=1.2, mah=2000,  imax=2.0, ri=0.03, max_s=10),
    "D alkaline (1.5 V, 12000 mAh)":     dict(v=1.5, mah=12000, imax=1.5, ri=0.10, max_s=8),
    "18650 Li-ion (3.7 V, 3000 mAh)":    dict(v=3.7, mah=3000,  imax=6.0, ri=0.05, max_s=6),
    "12 V 7 Ah lead-acid":               dict(v=12.0, mah=7000, imax=10.0, ri=0.03, max_s=2),
}


def awg_d_mm(n):
    return 0.127 * 92 ** ((36 - n) / 39)


def wire_area_m2(d_m):
    return math.pi * d_m ** 2 / 4


def choose_pack(v_min, i_peak, duty=1.0, hours=0.0, usable=0.8, v_max=None):
    """Smallest series/parallel pack for each cell type that still gives v_min under load."""
    out = []
    for name, c in CELLS.items():
        i_avg = i_peak * duty
        p = max(1, math.ceil(i_peak / c["imax"] - 1e-9))
        if hours > 0:
            p = max(p, math.ceil(i_avg * hours * 1000 / (c["mah"] * usable) - 1e-9))
        for s in range(1, c["max_s"] + 1):
            v_loaded = s * c["v"] - i_peak * s * c["ri"] / p
            if v_loaded >= v_min and (v_max is None or v_loaded <= v_max):
                out.append(dict(
                    cell=name, s=s, p=p, cells=s * p, v_loaded=v_loaded,
                    r_series=(v_loaded - v_min) / i_peak,
                    p_rs=i_peak ** 2 * (v_loaded - v_min) / i_peak,
                    hours=p * c["mah"] * usable / (i_avg * 1000)))
                break
    return sorted(out, key=lambda x: (x["cells"], x["p_rs"]))


def design_electromagnet(B_T, L_m, r_in_m, mu_r, max_layers, jmax, duty=1.0,
                         hours=0.0, rho=RHO["Copper"], prefer="Fewest batteries"):
    """Try every AWG gauge and layer count, pick supply, return ranked designs."""
    cands, min_j = [], None
    for awg in range(10, 37):
        d = awg_d_mm(awg) / 1000
        dins = d * 1.07 + 2e-5          # enamel adds a little
        A = wire_area_m2(d)
        tpl = int(L_m / dins)
        if tpl < 1:
            continue
        for layers in range(1, max_layers + 1):
            N = tpl * layers
            length = sum(tpl * 2 * math.pi * (r_in_m + (k + 0.5) * dins) for k in range(layers))
            r_mean = r_in_m + layers * dins / 2
            r_out = r_in_m + layers * dins
            geom = math.sqrt(L_m ** 2 + (2 * r_mean) ** 2)
            i_req = B_T * geom / (MU0 * mu_r * N)
            R = rho * length / A
            j = i_req / (A * 1e6)
            min_j = j if min_j is None else min(min_j, j)
            if j > jmax:
                continue
            packs = choose_pack(i_req * R, i_req, duty, hours)
            if not packs:
                continue
            pack = packs[0]
            p_coil = i_req ** 2 * R
            surface = 2 * math.pi * r_out * L_m + 2 * math.pi * (r_out ** 2 - r_in_m ** 2)
            dT = p_coil * duty / (10 * surface)      # natural convection, about 10 W/m2K
            ind = MU0 * mu_r * N ** 2 * math.pi * r_mean ** 2 / geom
            cands.append(dict(
                awg=awg, d_mm=d * 1e3, layers=layers, N=N, tpl=tpl, wire_m=length,
                mass_g=CU_DENSITY * A * length * 1e3, R=R, I=i_req, J=j, V_min=i_req * R,
                P_coil=p_coil, dT=dT, hot=dT > 80, r_out_mm=r_out * 1e3, r_mean_mm=r_mean * 1e3,
                L_mH=ind * 1e3, tau_ms=ind / R * 1e3, pack=pack, P_batt=pack["v_loaded"] * i_req))
    keys = {
        "Lowest power use":     lambda c: (c["hot"], c["P_batt"]),
        "Fewest batteries":     lambda c: (c["hot"], c["pack"]["cells"], c["P_batt"]),
        "Least copper wire":    lambda c: (c["hot"], c["wire_m"], c["P_batt"]),
        "Longest battery life": lambda c: (c["hot"], -round(c["pack"]["hours"], 1), c["P_batt"]),
        "Coolest coil":         lambda c: (round(c["dT"]), c["P_batt"]),
    }
    cands.sort(key=keys[prefer])
    return cands, min_j


def plan_battery(v_load, i_load, hours):
    # a load usually tolerates a few percent low, but not a much higher voltage
    return choose_pack(0.95 * v_load, i_load, 1.0, hours, v_max=1.25 * v_load + 0.5)


def heater_wire(V, P, rho, d_mm, rod_r_mm):
    R = V * V / P
    A = math.pi * (d_mm / 2) ** 2 * 1e-6
    L = R * A / rho
    surface_cm2 = math.pi * d_mm * 0.1 * L * 100
    return dict(R=R, I=P / V, L=L, N=L / (2 * math.pi * rod_r_mm * 1e-3),
                J=P / V / (A * 1e6), loading=P / surface_cm2,
                mass_g=8400 * A * L * 1e3)


def resistor_network(target, top=6):
    vals = [b * 10 ** k for k in range(0, 6) for b in E12[:-1]]
    res = [(abs(a - target) / target, f"{a:g} Ω alone", a) for a in vals]
    for i, a in enumerate(vals):
        for b in vals[i:]:
            s, p = a + b, a * b / (a + b)
            res.append((abs(s - target) / target, f"{a:g} Ω + {b:g} Ω in series", s))
            res.append((abs(p - target) / target, f"{a:g} Ω ∥ {b:g} Ω in parallel", p))
    res.sort(key=lambda x: (round(x[0], 6), len(x[1])))
    return [(d, v, 100 * e) for e, d, v in res[:top]]


def compass_current(theta_deg, d_m, N, Be_uT):
    return math.tan(math.radians(theta_deg)) * Be_uT * 1e-6 * 2 * math.pi * d_m / (MU0 * N)


def compass_angle(I, d_m, N, Be_uT):
    Bw = MU0 * N * I / (2 * math.pi * d_m) * 1e6
    return Bw, math.degrees(math.atan(Bw / Be_uT))
