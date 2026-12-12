"""Step 5: probability that a given person on the sunlit side of Earth facing Voyager 1 reflected
at least one photon that was recorded in the Pale Blue Dot frames.

Model (all inputs and ranges are documented in docs/METHODS.md, section 6):
 * A person = vertical Lambertian cylinder (height h, radius r, albedo rho) standing outdoors, plus a
   horizontal Lambertian 'top' (head and shoulders, area a_top) seen from above.
   Radiant intensity towards Voyager:
       I = rho * E_sun / pi * [ h * r * sin(z0) * sin(z) * G(dAz) + a_top * cos(z0) * cos(z) ]
   with G(d) = [(pi - d) cos d + sin d] / 2  (exact integral over the lit-and-seen part of the cylinder),
   z0, z = solar and spacecraft zenith angles, dAz = their azimuth difference.
 * Sunlight and the reflected photons are attenuated along both slant paths:
   T = exp(-tau(lambda) * [m(z0) + m(z)]), Rayleigh (Bodhaine et al. 1999 fit) + aerosol, Kasten & Young (1989) air mass.
 * Expected recorded photons from the person in frame k:
   lambda_k = t_k * A_eff * Int[ Phi_sun(lambda) * T * tau_opt * tau_filt_k ] d lambda * (I/E_sun) / Delta^2
   (A_eff = pi/4 (f/8.5)^2, Phi_sun = AM0 photon irradiance at Earth). Total lambda = sum over the 3 frames.
   The throughput includes the vidicon's relative spectral response, so lambda counts photons the camera
   could register (upper bound: the absolute quantum efficiency, unknown, is <= 1).
 * P(person in the picture) = 1 - exp(-lambda)   (Poisson).
 * 'Good side' = Sun above the horizon AND Voyager above the horizon.
Averages: (a) over area of the good side, (b) over people, using the GHS-POP 1990 population grid (JRC).
Real-world factors (being outdoors; clouds from the real GridSat-B1 field) are reported separately.
All headline numbers are Monte Carlo medians with 68 % ranges.
"""
import json, zipfile, numpy as np, spiceypy as sp, pvlib
from common import *
from photometry import T4, FCOL

RES = 0.5                                   # grid resolution (deg)
N_MC = 400
rng = np.random.default_rng(14021990)

def kasten_young(zen_deg):
    z = np.clip(zen_deg, 0, 90)
    return 1.0 / (np.cos(np.radians(z)) + 0.50572 * (96.07995 - z) ** -1.6364)

def tau_rayleigh(lam_nm):                    # Bodhaine et al. (1999) eq. 30, sea level
    l = lam_nm / 1000.0
    return 0.0021520 * (1.0455996 - 341.29061 * l ** -2 - 0.90230850 * l ** 2) / (1 + 0.0027059889 * l ** -2 - 85.968563 * l ** 2)

def grid():
    lat = np.arange(-90 + RES / 2, 90, RES); lon = np.arange(-180 + RES / 2, 180, RES)
    LON, LAT = np.meshgrid(lon, lat)
    area = (np.radians(RES) * 6371.0088e3) ** 2 * np.cos(np.radians(LAT))      # m^2 per cell (sphere)
    return LAT, LON, area

def local_angles(LAT, LON, vec_body):
    """zenith angle and azimuth of a direction (unit vector, body-fixed) at each cell (spherical Earth)."""
    la, lo = np.radians(LAT), np.radians(LON)
    up = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)
    east = np.stack([-np.sin(lo), np.cos(lo), np.zeros_like(lo)], -1)
    north = np.cross(up, east)
    c = up @ vec_body
    az = np.arctan2(east @ vec_body, north @ vec_body)
    return np.degrees(np.arccos(np.clip(c, -1, 1))), az

def population():
    """GHS-POP R2023A, epoch 1990, 30 arcsec, WGS84 -> aggregated to RES degrees."""
    import rasterio
    z = DATA / "ghsl" / "GHS_POP_E1990_GLOBE_R2023A_4326_30ss_V1_0.zip"
    cache = DATA / "ghsl" / f"pop1990_{RES}deg.npy"
    if cache.exists():
        return np.load(cache)
    name = [n for n in zipfile.ZipFile(z).namelist() if n.endswith(".tif")][0]
    nlat, nlon = int(180 / RES), int(360 / RES)
    out = np.zeros((nlat, nlon))
    with rasterio.open(f"zip://{z}!{name}") as src:
        T = src.transform; f = int(round(RES / T.a))
        c0 = int(round((-180.0 - T.c) / T.a))            # first column whose west edge is at -180
        for r0 in range(0, src.height, 1200):
            h = min(1200, src.height - r0)
            a = src.read(1, window=((r0, r0 + h), (c0, c0 + nlon * f))).astype(float)
            a[~np.isfinite(a) | (a < 0)] = 0
            a = a.reshape(h, nlon, f).sum(2)
            latc = T.f + (r0 + np.arange(h) + 0.5) * T.e   # row-centre latitudes
            rows = np.clip(((latc + 90) / RES).astype(int), 0, nlat - 1)
            np.add.at(out, rows, a)
    np.save(cache, out)
    return out

def main():
    for k in ["naif0012.tls", "pck00011.tpc", "earth_620120_260806.bpc", "de440s.bsp", "Voyager_1.a54206u_V0.2_merged.bsp"]:
        sp.furnsh(str(KERNELS / k))
    geo = json.load(open(RESULTS / "geometry.json"))["primary"]
    LAT, LON, area = grid()
    lam = np.arange(350, 651, 10.0)
    am0 = pvlib.spectrum.get_reference_spectra(standard="ASTM G173-03")["extraterrestrial"]
    S1 = np.interp(lam, am0.index.values.astype(float), am0.values)          # W m-2 nm-1 at 1 AU
    tauR = tau_rayleigh(lam)
    A_eff = np.pi / 4 * (NA_FOCAL_MM / NA_FNUMBER_NOMINAL / 1000) ** 2
    frames = []
    for s, info in EARTH_FRAMES.items():
        g = geo[s]; et = g["et"]
        pe, lt = sp.spkpos("EARTH", et, "J2000", "CN+S", "-31"); ete = et - lt
        M = sp.pxform("J2000", "ITRF93", ete)
        v = M @ (-pe / np.linalg.norm(pe))
        sun = M @ sp.spkpos("SUN", ete, "J2000", "CN+S", "EARTH")[0]
        rE = np.linalg.norm(sun) / AU_KM; sun /= np.linalg.norm(sun)
        z0, az0 = local_angles(LAT, LON, sun); z, az = local_angles(LAT, LON, v)
        d = np.abs((az0 - az + np.pi) % (2 * np.pi) - np.pi)
        G = ((np.pi - d) * np.cos(d) + np.sin(d)) / 2
        good = (z0 < 90) & (z < 90)
        side = np.where(good, np.sin(np.radians(z0)) * np.sin(np.radians(z)) * G, 0.0)
        top = np.where(good, np.cos(np.radians(z0)) * np.cos(np.radians(z)), 0.0)
        airm = kasten_young(z0) + kasten_young(z)
        # photon weight per nm: t * A * Phi_sun * tau_opt * tau_filt / Delta^2  [photons per (m^2 of rho*h*r/pi ...)]
        phi = S1 / rE ** 2 * lam * 1e-9 / (H * C)                              # photons s-1 m-2 nm-1
        # optics x filter x relative vidicon response (peak 1): photons the camera could register
        thr = (np.interp(lam, T4[:, 0], T4[:, 2]) * np.interp(lam, T4[:, 0], T4[:, FCOL[info["filter"]]])
               * np.interp(lam, T4[:, 0], T4[:, 1]))
        w = info["exp_s"] * A_eff * phi * thr * 10.0 / (g["distance_km"] * 1e3) ** 2   # 10 nm bins
        frames.append(dict(s=s, good=good, side=side, top=top, airm=airm, w=w, z0=z0, z=z))
    good_any = frames[0]["good"]
    pop = population()
    sel = good_any
    print("good-side area fraction of Earth: %.4f; 1990 population there: %.3e (world %.3e)"
          % (area[sel].sum() / area.sum(), pop[sel].sum(), pop.sum()))

    def lam_cells(rho, h, r, a_top, tau_a550, alpha_ang=1.3):
        tau = tauR + tau_a550 * (lam / 550.0) ** -alpha_ang
        tot = 0.0
        for F in frames:
            T = np.exp(-np.outer(F["airm"][sel], tau))                        # cells x lambda
            geomA = h * r * F["side"][sel] + a_top * F["top"][sel]             # m^2
            tot = tot + rho / np.pi * geomA * (T @ F["w"])
        return tot

    A = area[sel]; Pp = pop[sel]
    # real cloud opacity at that hour (GridSat-B1 IR, same mapping as the rendering), per cell
    from render_earth import cloud_field
    clat, clon, Tb, _ = cloud_field(geo["055590.004"]["earth_emission_utc"].replace("T", " "))
    # GridSat-B1 covers only +-70 deg latitude: cells poleward of that take the edge row (clip below), and
    # pixels with no valid IR value get opacity 0.5. Both affect a negligible share of the population.
    ci = np.clip(np.round((LAT[sel] - clat[0]) / (clat[1] - clat[0])).astype(int), 0, len(clat) - 1)
    cj = np.clip(np.round((LON[sel] - clon[0]) / (clon[1] - clon[0])).astype(int), 0, len(clon) - 1)
    Tcell = Tb[ci, cj]
    cloud = np.where(np.isnan(Tcell), 0.5, np.clip((283.0 - Tcell) / 45.0, 0, 1))
    res = dict(grid_deg=RES, basis="All headline values are Monte Carlo medians with 16-84 % (68 %) ranges; "
               "'nominal' values (single parameter set) are given for reference only.",
               good_side_area_fraction=float(A.sum() / area.sum()), good_side_population_1990=float(Pp.sum()),
               world_population_grid_1990=float(pop.sum()),
               population_weighted_cloud_opacity=float((cloud * Pp).sum() / Pp.sum()))
    nominal = dict(rho=0.30, h=1.65, r=0.15, a_top=0.10, tau_a550=0.10)
    lc_nom = lam_cells(**nominal); P_nom = -np.expm1(-lc_nom)
    res["nominal_parameters"] = nominal
    res["nominal_reference"] = dict(area_mean_probability=float((P_nom * A).sum() / A.sum()),
                                    population_mean_probability=float((P_nom * Pp).sum() / Pp.sum()),
                                    max_probability=float(P_nom.max()),
                                    expected_people_if_everyone_outdoors_clear_sky=float((P_nom * Pp).sum()))
    cities = {"Manila": (14.6, 121.0), "Shanghai": (31.2, 121.5), "Tokyo": (35.7, 139.7), "Sydney": (-33.9, 151.2),
              "Jakarta": (-6.2, 106.8), "Hong Kong": (22.3, 114.2), "Beijing": (39.9, 116.4), "Perth": (-31.95, 115.86)}
    cidx = {}
    for name, (la, lo) in cities.items():
        i = int((la + 90) / RES); j = int((lo + 180) / RES)
        m = np.zeros_like(sel); m[i, j] = True
        cidx[name] = (i, j, int(np.where(m[sel])[0][0]) if sel[i, j] else None)
    inh = Pp > 1000
    # Monte Carlo over person, atmosphere and behaviour parameters
    mc, maps, cityv, best_any, best_inh = [], [], {c: [] for c in cities}, [], []
    for it in range(N_MC):
        p = dict(rho=rng.uniform(0.10, 0.50), h=rng.uniform(1.50, 1.80), r=rng.uniform(0.12, 0.18), a_top=rng.uniform(0.07, 0.15),
                 tau_a550=rng.uniform(0.05, 0.30))
        thr_scale = rng.normal(1.0, 0.05)                 # optics/filter/vidicon response data, aperture
        Pi = -np.expm1(-lam_cells(**p) * thr_scale)
        f_out = rng.uniform(0.05, 0.30)                   # fraction of people outdoors (06-10 local time, weekday)
        Tc = rng.uniform(0.2, 0.5)                        # one-way diffuse transmission of an overcast cloud deck
        cf = (1 - cloud) + cloud * Tc ** 2                # per-cell factor from the real cloud field
        mc.append([(Pi * A).sum() / A.sum(), (Pi * Pp).sum() / Pp.sum(), (Pi * Pp).sum(),
                   (Pi * Pp * cf).sum() * f_out])
        maps.append(Pi.astype(np.float32))
        for c, (i, j, k) in cidx.items():
            if k is not None: cityv[c].append(Pi[k])
        best_any.append(Pi.max()); best_inh.append(Pi[inh].max())
    mc = np.array(mc)
    q = lambda a: dict(median=float(np.median(a)), p16=float(np.percentile(a, 16)), p84=float(np.percentile(a, 84)),
                       p2_5=float(np.percentile(a, 2.5)), p97_5=float(np.percentile(a, 97.5)))
    res["monte_carlo"] = dict(n=N_MC, area_mean_probability=q(mc[:, 0]), population_mean_probability=q(mc[:, 1]),
                              expected_people_everyone_outdoors_clear=q(mc[:, 2]),
                              expected_people_realistic=q(mc[:, 3]),
                              max_probability_anywhere=q(best_any), max_probability_inhabited_cell=q(best_inh))
    med = np.median(np.array(maps), axis=0)
    b = np.argmax(med); res["best_location_anywhere"] = dict(lat=float(LAT[sel][b]), lon=float(LON[sel][b]))
    b = np.argmax(np.where(inh, med, -1))
    res["best_inhabited_cell"] = dict(lat=float(LAT[sel][b]), lon=float(LON[sel][b]), population_1990=float(Pp[b]))
    res["cities"] = {}
    for c, (i, j, k) in cidx.items():
        d = dict(sun_elevation_deg=float(90 - frames[0]["z0"][i, j]), voyager_elevation_deg=float(90 - frames[0]["z"][i, j]))
        if k is None:
            d["on_good_side"] = False
        else:
            d.update(probability=q(cityv[c]), nominal_reference=float(P_nom[k]))
        res["cities"][c] = d
    save_json(res, "probability.json")
    full = np.full(LAT.shape, np.nan); full[sel] = med; np.save(RESULTS / "probability_map.npy", full)
    print(json.dumps({k: res[k] for k in ("nominal_reference", "monte_carlo", "best_location_anywhere", "best_inhabited_cell", "cities")}, indent=1))

if __name__ == "__main__":
    main()
