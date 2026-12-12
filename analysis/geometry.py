"""Step 1: viewing geometry of Earth from Voyager 1 at the three Pale Blue Dot exposures (SPICE).

Times: the frame times are spacecraft event times (SCET, UTC at the spacecraft) reconstructed from the
FDS count by NAIF 'chronos' for FDS epoch 4 and recorded in the VICAR labels (CHRONOS_SCET_V_1_4).
Two independent Voyager 1 trajectory solutions are compared:
  A) Voyager_1.a54206u_V0.2_merged.bsp  (NAIF, reconstructed, used as primary)
  B) vgr1.x2100.bsp                      (NAIF, older long-term trajectory file)
JPL Horizons (third, independent service) is queried in horizons_check.py.
"""
import numpy as np, spiceypy as sp
from common import *

def furnsh(spk):
    sp.kclear()
    for k in ["naif0012.tls", "pck00011.tpc", "earth_620120_260806.bpc", "de440s.bsp", spk]:
        sp.furnsh(str(KERNELS / k))

def lambert_phase(a):
    return (np.sin(a) + (np.pi - a) * np.cos(a)) / np.pi

def geometry_at(scet_utc):
    et = sp.str2et(scet_utc.replace("T", " ").rstrip("Z") + " UTC")
    pe, lt = sp.spkpos("EARTH", et, "J2000", "CN+S", "-31")          # apparent Earth from V1
    ps, _ = sp.spkpos("SUN", et, "J2000", "CN+S", "-31")
    d = np.linalg.norm(pe)
    et_emit = et - lt
    phase = sp.phaseq(et, "EARTH", "SUN", "-31", "CN+S")
    re, _, rp = sp.bodvrd("EARTH", "RADII", 3)[1]; f = (re - rp) / re
    out = dict(scet_utc=scet_utc, et=et,
               earth_emission_utc=sp.et2utc(et_emit, "ISOC", 1),
               light_time_h=lt / 3600, distance_km=d, distance_au=d / AU_KM,
               sun_earth_elongation_deg=np.degrees(sp.vsep(pe, ps)),
               phase_angle_deg=np.degrees(phase),
               illuminated_fraction=(1 + np.cos(phase)) / 2,
               lambert_phase_function=lambert_phase(phase))
    rr, ra, dec = sp.recrad(pe); out.update(earth_ra_deg=np.degrees(ra), earth_dec_deg=np.degrees(dec))
    Rmean = (2 * re + rp) / 3
    out["angular_diameter_rad"] = 2 * Rmean / d
    out["angular_diameter_pixels"] = 2 * Rmean / d / NA_PIXEL_RAD
    out["disk_solid_angle_over_pixel"] = np.pi * (Rmean / d) ** 2 / NA_PIXEL_RAD ** 2
    out["earth_sun_distance_au"] = np.linalg.norm(sp.spkpos("SUN", et_emit, "J2000", "CN", "EARTH")[0]) / AU_KM
    # sub-spacecraft point: two conventions
    for method, tag in [("NEAR POINT/ELLIPSOID", "nearpoint"), ("INTERCEPT/ELLIPSOID", "intercept")]:
        spnt, _, _ = sp.subpnt(method, "EARTH", et, "ITRF93", "CN+S", "-31")
        lon, lat, _ = sp.recgeo(spnt, re, f)
        _, clon, clat = sp.reclat(spnt)
        out[f"subV1_{tag}_geodetic_lat_deg"] = np.degrees(lat)
        out[f"subV1_{tag}_geocentric_lat_deg"] = np.degrees(clat)
        out[f"subV1_{tag}_lon_deg_east"] = np.degrees(lon)
    ssp, _, _ = sp.subslr("NEAR POINT/ELLIPSOID", "EARTH", et_emit, "ITRF93", "CN+S", "EARTH")
    lon, lat, _ = sp.recgeo(ssp, re, f)
    out["subsolar_geodetic_lat_deg"] = np.degrees(lat); out["subsolar_lon_deg_east"] = np.degrees(lon)
    # local apparent solar time at the sub-spacecraft point
    lst = ((out["subV1_nearpoint_lon_deg_east"] - out["subsolar_lon_deg_east"]) / 15.0 + 12) % 24
    out["local_solar_time_at_subV1_h"] = lst
    # spacecraft heliocentric position
    pv, _ = sp.spkpos("-31", et, "ECLIPJ2000", "NONE", "SUN"); _, lo, la = sp.reclat(pv)
    out.update(v1_helio_ecl_lat_deg=np.degrees(la), v1_helio_ecl_lon_deg=np.degrees(lo),
               v1_sun_distance_au=np.linalg.norm(pv) / AU_KM)
    return out

def main():
    res = {}
    for spk in ["Voyager_1.a54206u_V0.2_merged.bsp", "vgr1.x2100.bsp"]:
        furnsh(spk)
        res[spk] = {}
        for s in EARTH_FRAMES:
            _, lab = read_vicar(frame_path(s))
            res[spk][s] = geometry_at(lab["CHRONOS_SCET_V_1_4"])
            res[spk][s]["filter"] = lab["FILTER_NAME"]; res[spk][s]["exposure_ms"] = float(lab["EXPOSURE_DURATION"])
    A, B = res["Voyager_1.a54206u_V0.2_merged.bsp"], res["vgr1.x2100.bsp"]
    diff = {s: {k: A[s][k] - B[s][k] for k in A[s] if isinstance(A[s][k], float)} for s in A}
    save_json(dict(primary=A, alternate_trajectory=B, primary_minus_alternate=diff), "geometry.json")
    for s, g in A.items():
        print(f"{s} {g['filter']:6s} SCET {g['scet_utc']}  emitted {g['earth_emission_utc']}  "
              f"d={g['distance_au']:.4f} AU  phase={g['phase_angle_deg']:.3f}  illum={g['illuminated_fraction']:.3f}  "
              f"diam={g['angular_diameter_pixels']:.3f} px  subV1=({g['subV1_nearpoint_geodetic_lat_deg']:.3f}N,"
              f"{g['subV1_nearpoint_lon_deg_east']:.3f}E)  subsolar=({g['subsolar_geodetic_lat_deg']:.3f},"
              f"{g['subsolar_lon_deg_east']:.3f})  LST={g['local_solar_time_at_subV1_h']:.2f} h")
    print("max |primary-alternate| subV1 lon (deg):", max(abs(d['subV1_nearpoint_lon_deg_east']) for d in diff.values()),
          " distance (km):", max(abs(d['distance_km']) for d in diff.values()))

if __name__ == "__main__":
    main()
