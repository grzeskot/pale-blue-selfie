"""Consistency check of step 5 by a second computational route (tests the code, not the physics).

Route A (probability.py): photons from a person computed on a full spectral grid from the solar spectrum,
the person model, the atmosphere and the camera throughput.
Route B (this file): photons from a person = photons attributed to the whole Earth in each frame x
(intensity of the person / intensity of the whole Earth measured in that frame), with the atmosphere
evaluated at a single effective wavelength. Because the photon count of Earth was itself derived from the
measured reflectance with the same throughput model, the measured brightness cancels: agreement shows that
the two implementations are consistent (expected to ~10 % from the effective-wavelength shortcut).
The physical cross-check of the photon budget is the comparison of the measured Earth brightness with the
independent prior (photometry.py, Robinson 2025) and the Jupiter calibration test.
"""
import json, numpy as np, spiceypy as sp
from common import *
import probability as P

def main():
    for k in ["naif0012.tls", "pck00011.tpc", "earth_620120_260806.bpc", "de440s.bsp", "Voyager_1.a54206u_V0.2_merged.bsp"]:
        sp.furnsh(str(KERNELS / k))
    geo = json.load(open(RESULTS / "geometry.json"))["primary"]
    ph = json.load(open(RESULTS / "photometry.json"))["earth"]
    prob = json.load(open(RESULTS / "probability.json")); nom = prob["nominal_parameters"]
    out = {}
    for city, (la, lo) in {"Sydney": (-33.9, 151.2), "Tokyo": (35.7, 139.7), "Manila": (14.6, 121.0), "Perth": (-31.95, 115.86)}.items():
        LAT, LON = np.array([[la]]), np.array([[lo]]); tot = 0.0
        for s in EARTH_FRAMES:
            g = geo[s]; et = g["et"]
            pe, lt = sp.spkpos("EARTH", et, "J2000", "CN+S", "-31"); ete = et - lt
            M = sp.pxform("J2000", "ITRF93", ete)
            v = M @ (-pe / np.linalg.norm(pe)); sun = M @ sp.spkpos("SUN", ete, "J2000", "CN+S", "EARTH")[0]; sun /= np.linalg.norm(sun)
            z0, a0 = P.local_angles(LAT, LON, sun); z, a = P.local_angles(LAT, LON, v)
            d = abs((a0 - a + np.pi) % (2 * np.pi) - np.pi); G = ((np.pi - d) * np.cos(d) + np.sin(d)) / 2
            geomA = (nom["h"] * nom["r"] * np.sin(np.radians(z0)) * np.sin(np.radians(z)) * G
                     + nom["a_top"] * np.cos(np.radians(z0)) * np.cos(np.radians(z)))
            leff = ph[s]["effective_wavelength_nm"]
            tau = P.tau_rayleigh(leff) + nom["tau_a550"] * (leff / 550) ** -1.3
            T = np.exp(-tau * (P.kasten_young(z0) + P.kasten_young(z)))
            tot += float((ph[s]["photons_registrable"] * nom["rho"] * geomA * T / (ph[s]["X_sr"] * (g["distance_km"] * 1e3) ** 2)).item())
        out[city] = dict(route_B_ratio_to_measured_earth=tot, route_A_model=prob["cities"][city]["nominal_reference"],
                         B_over_A=tot / prob["cities"][city]["nominal_reference"])
        print(city, out[city])
    save_json(out, "crosscheck_ratio.json")

if __name__ == "__main__":
    main()
