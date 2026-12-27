"""Sensitivity of the person-in-the-picture probability to the person's albedo rho.

Answers an RNAAS editor's question. Uses exactly the model and inputs of probability.py (same geometry,
atmosphere, camera throughput, population grid). For each fixed rho the other parameters (h, r, a_top, tau_a,
throughput) are drawn as in probability.py, so each row is a Monte Carlo median with its 68 % range.

Because the person's radiant intensity is proportional to rho, lambda (expected registered photons) is exactly
proportional to rho, and P = 1 - exp(-lambda) ~ lambda is proportional to rho to better than 1e-9.
Output: results/albedo_sensitivity.json
"""
import json, numpy as np, spiceypy as sp, pvlib
from common import *
from photometry import T4, FCOL
import probability as PR

N_MC = 400
RHOS = [0.05, 0.10, 0.20, 0.30, 0.40, 0.50, 0.80]


def setup():
    for k in ["naif0012.tls", "pck00011.tpc", "earth_620120_260806.bpc", "de440s.bsp", "Voyager_1.a54206u_V0.2_merged.bsp"]:
        sp.furnsh(str(KERNELS / k))
    geo = json.load(open(RESULTS / "geometry.json"))["primary"]
    LAT, LON, area = PR.grid()
    lam = np.arange(350, 651, 10.0)
    am0 = pvlib.spectrum.get_reference_spectra(standard="ASTM G173-03")["extraterrestrial"]
    S1 = np.interp(lam, am0.index.values.astype(float), am0.values)
    tauR = PR.tau_rayleigh(lam)
    A_eff = np.pi / 4 * (NA_FOCAL_MM / NA_FNUMBER_NOMINAL / 1000) ** 2
    frames = []
    for s, info in EARTH_FRAMES.items():          # identical to probability.main()
        g = geo[s]; et = g["et"]
        pe, lt = sp.spkpos("EARTH", et, "J2000", "CN+S", "-31"); ete = et - lt
        M = sp.pxform("J2000", "ITRF93", ete)
        v = M @ (-pe / np.linalg.norm(pe))
        sun = M @ sp.spkpos("SUN", ete, "J2000", "CN+S", "EARTH")[0]
        rE = np.linalg.norm(sun) / AU_KM; sun /= np.linalg.norm(sun)
        z0, az0 = PR.local_angles(LAT, LON, sun); z, az = PR.local_angles(LAT, LON, v)
        d = np.abs((az0 - az + np.pi) % (2 * np.pi) - np.pi)
        G = ((np.pi - d) * np.cos(d) + np.sin(d)) / 2
        good = (z0 < 90) & (z < 90)
        side = np.where(good, np.sin(np.radians(z0)) * np.sin(np.radians(z)) * G, 0.0)
        top = np.where(good, np.cos(np.radians(z0)) * np.cos(np.radians(z)), 0.0)
        airm = PR.kasten_young(z0) + PR.kasten_young(z)
        phi = S1 / rE ** 2 * lam * 1e-9 / (H * C)
        thr = (np.interp(lam, T4[:, 0], T4[:, 2]) * np.interp(lam, T4[:, 0], T4[:, FCOL[info["filter"]]])
               * np.interp(lam, T4[:, 0], T4[:, 1]))
        w = info["exp_s"] * A_eff * phi * thr * 10.0 / (g["distance_km"] * 1e3) ** 2
        frames.append(dict(good=good, side=side, top=top, airm=airm, w=w))
    sel = frames[0]["good"]
    return lam, tauR, frames, sel, area[sel], PR.population()[sel]


def main():
    lam, tauR, frames, sel, A, Pp = setup()

    def lam_cells(rho, h, r, a_top, tau_a550, alpha_ang=1.3):
        tau = tauR + tau_a550 * (lam / 550.0) ** -alpha_ang
        tot = 0.0
        for F in frames:
            T = np.exp(-np.outer(F["airm"][sel], tau))
            tot = tot + rho / np.pi * (h * r * F["side"][sel] + a_top * F["top"][sel]) * (T @ F["w"])
        return tot

    rng = np.random.default_rng(14021990)
    draws = [dict(h=rng.uniform(1.50, 1.80), r=rng.uniform(0.12, 0.18), a_top=rng.uniform(0.07, 0.15),
                  tau_a550=rng.uniform(0.05, 0.30), thr=rng.normal(1.0, 0.05)) for _ in range(N_MC)]
    # lambda per unit albedo for each draw (lambda is linear in rho)
    unit = [lam_cells(1.0, d["h"], d["r"], d["a_top"], d["tau_a550"]) * d["thr"] for d in draws]
    q = lambda a: dict(median=float(np.median(a)), p16=float(np.percentile(a, 16)), p84=float(np.percentile(a, 84)))
    rows = {}
    for rho in RHOS:
        pm = [float((-np.expm1(-rho * u) * Pp).sum() / Pp.sum()) for u in unit]
        ex = [float((-np.expm1(-rho * u) * Pp).sum()) for u in unit]
        rows[f"{rho:.2f}"] = dict(population_mean_probability=q(pm), one_in_billion=1e-9 / np.median(pm),
                                  expected_people_everyone_outdoors_clear=q(ex))
    lin = max(abs(rows[k]["population_mean_probability"]["median"] / float(k)
                  / (rows["0.30"]["population_mean_probability"]["median"] / 0.30) - 1) for k in rows)
    res = dict(note="Person albedo rho fixed per row; h, r, a_top, tau_a(550), throughput drawn as in probability.py "
                    "(N=%d). P is proportional to rho." % N_MC,
               max_relative_deviation_from_linearity=lin, rows=rows)
    save_json(res, "albedo_sensitivity.json")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
