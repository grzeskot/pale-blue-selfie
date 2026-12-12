"""Step 3: aperture photometry of Earth (and of Jupiter, as an in-flight calibration check),
conversion of DN to reflectance with the Danielson et al. (1981) calibration, and photon counts.

Definitions
  dDN      : background-subtracted DN summed over the aperture
  X        : sum over pixels of (I/F) * pixel solid angle  [sr]
             (I/F)_pix = dDN_pix / (omega0 * t) * (r_sun / 5.2 AU)^2       (Danielson et al. 1981, eqs. 5-6)
  pPhi     : X / (pi R^2 / Delta^2) = disk-integrated reflectance (geometric albedo x phase function)
  photons  : photons from Earth that the camera could register in one exposure: passed the telescope optics
             and the filter, weighted by the vidicon's relative spectral response (Danielson Table 4;
             AM0 solar spectrum ASTM G173-03). Upper bound on photoelectrons (absolute QE unknown, <= 1).
"""
import json, numpy as np, spiceypy as sp
from scipy import ndimage as nd
import pvlib
from common import *
from locate_earth import residual, spike_mask

JUPITER_FRAMES = {"055580.024": "VIOLET", "055590.001": "BLUE", "055590.002": "GREEN"}
APERTURES = [1.5, 2, 3, 4, 5, 6]
ADOPTED_R = 3.0
V_SUN = -26.76       # Willmer (2018, ApJS 236, 47)

# Danielson et al. (1981) Table 4, Voyager 1 narrow-angle: wavelength, vidicon(rel), optics, violet, blue, green1
T4 = np.array([
[350,0.590,0.333,0.060,0.000,0.000],[360,0.660,0.348,0.285,0.000,0.000],[370,0.760,0.363,0.625,0.000,0.000],
[380,0.790,0.379,0.815,0.000,0.000],[390,0.850,0.372,0.915,0.000,0.000],[400,0.900,0.378,0.915,0.000,0.000],
[410,0.960,0.390,0.927,0.005,0.000],[420,0.990,0.406,0.937,0.030,0.000],[430,1.000,0.436,0.835,0.175,0.000],
[440,0.990,0.454,0.600,0.775,0.000],[450,0.960,0.464,0.275,0.880,0.000],[460,0.930,0.475,0.055,0.820,0.000],
[470,0.860,0.483,0.023,0.865,0.000],[480,0.790,0.491,0.010,0.930,0.003],[490,0.730,0.494,0.000,0.955,0.010],
[500,0.670,0.497,0.000,0.930,0.030],[510,0.630,0.499,0.000,0.875,0.075],[520,0.600,0.498,0.000,0.790,0.200],
[530,0.610,0.497,0.000,0.585,0.350],[540,0.620,0.496,0.000,0.310,0.840],[550,0.610,0.492,0.000,0.115,0.865],
[560,0.570,0.492,0.000,0.047,0.880],[570,0.520,0.483,0.000,0.020,0.935],[580,0.460,0.471,0.000,0.010,0.963],
[590,0.380,0.462,0.000,0.005,0.970],[600,0.310,0.455,0.000,0.003,0.973],[610,0.240,0.442,0.000,0.000,0.960],
[620,0.160,0.426,0.000,0.000,0.930],[630,0.110,0.412,0.000,0.000,0.940],[640,0.060,0.396,0.007,0.000,0.887],
[650,0.000,0.380,0.015,0.000,0.910]])
FCOL = {"VIOLET": 3, "BLUE": 4, "GREEN": 5}

def blemish_mask():
    m = np.zeros((800, 800), bool)
    for s in REFERENCE_FRAMES:
        m |= residual(read_vicar(frame_path(s))[0]) > 4
    return nd.binary_dilation(m, iterations=1)

def ray_slope(img):
    """Slope dx/dy of the brightest scattered-light ray (sunlight scattered inside the camera)."""
    im = nd.median_filter(img.astype(float), 7)
    sm = nd.gaussian_filter(im, 4) - nd.gaussian_filter(im, 40)
    ys = np.arange(80, 780, 20); xs = [np.argmax(sm[y, 150:450]) + 150 for y in ys]
    a, b = np.polyfit(ys, xs, 1)
    return a, b

def aperture_photometry(img, y0, x0, bad, rng, along_ray=None):
    im = img.astype(float)
    yy, xx = np.mgrid[:800, :800]
    # centroid (5x5, positive residual)
    r = residual(img)
    sub = np.clip(r[y0-2:y0+3, x0-2:x0+3], 0, None); cy, cx = nd.center_of_mass(sub)
    yc, xc = y0 - 2 + cy, x0 - 2 + cx

    def phot(yc, xc, rap):
        d = np.hypot(yy - yc, xx - xc)
        ann = (d >= 8) & (d <= 15) & ~bad
        A = np.c_[np.ones(ann.sum()), yy[ann] - yc, xx[ann] - xc]; z = im[ann]
        keep = np.ones(len(z), bool)
        for _ in range(3):        # plane fit with 3-sigma clipping
            c, *_ = np.linalg.lstsq(A[keep], z[keep], rcond=None)
            res = z - A @ c; s = np.std(res[keep]); keep = np.abs(res) < 3 * s
        ap = d <= rap
        bgp = c[0] + c[1] * (yy[ap] - yc) + c[2] * (xx[ap] - xc)
        return float((im[ap] - bgp).sum()), int(ap.sum()), float(c[0])

    out = dict(line=yc, sample=xc, curve_of_growth={}, empty_aperture_sigma={})
    for rap in APERTURES:
        out["curve_of_growth"][rap] = phot(yc, xc, rap)[0]
    # empty-aperture noise and bias: the same procedure applied at source-free positions.
    # For Earth the positions lie on the same scattered-light ray, at the same offset from its centre line,
    # 20-300 px away along the ray, so that the (non-planar) ray profile biases them exactly as it biases Earth.
    for rap in APERTURES:
        vals = []; tries = 0
        while len(vals) < 150 and tries < 20000:
            tries += 1
            if along_ray is None:
                a, rr = rng.uniform(0, 2 * np.pi), rng.uniform(25, 120)
                yt, xt = yc + rr * np.sin(a), xc + rr * np.cos(a)
            else:
                dy = rng.choice([-1, 1]) * rng.uniform(20, 300)
                yt, xt = yc + dy, xc + along_ray * dy
            if not (60 < yt < 770 and 35 < xt < 765): continue
            if bad[int(yt)-8:int(yt)+9, int(xt)-8:int(xt)+9].any(): continue
            vals.append(phot(yt, xt, rap)[0])
        v = np.array(vals); out["empty_aperture_sigma"][rap] = float(1.4826 * np.median(np.abs(v - np.median(v))))
        out.setdefault("empty_aperture_bias", {})[rap] = float(np.median(v))
    out["background_dn"] = phot(yc, xc, ADOPTED_R)[2]
    return out

def am0():
    s = pvlib.spectrum.get_reference_spectra(standard="ASTM G173-03")["extraterrestrial"]   # W m-2 nm-1 at 1 AU
    return s.index.values.astype(float), s.values

def band_photons(filt, X, r_sun_au, t_s):
    """Photons from a source of integrated reflectance X [sr] with a solar-like spectrum (flat reflectance
    inside the band) in one exposure.
      photons_registrable : passed optics + filter AND weighted by the vidicon's relative spectral response
                            (Danielson Table 4, peak = 1). This is the number of photons the camera could have
                            registered; it is an upper bound on photoelectrons because absolute QE <= 1.
      photons_through_optics_350_650nm : passed optics + filter between 350 and 650 nm, no detector weighting
                            (the v0.1 definition; diagnostic only).
    """
    lam, S = am0()
    w = np.arange(350, 651, 1.0)
    S = np.interp(w, lam, S) / r_sun_au ** 2                      # W m-2 nm-1 at the body
    opt = np.interp(w, T4[:, 0], T4[:, 2]); flt = np.interp(w, T4[:, 0], T4[:, FCOL[filt]])
    vid = np.interp(w, T4[:, 0], T4[:, 1])
    F = X / np.pi * S                                             # W m-2 nm-1 at the spacecraft
    # entrance pupil of f/8.5; the Cassegrain central obstruction is assumed to be inside the Table 4
    # 'optics' transmission (f/8.5 with optics ~0.49 reproduces the measured T/12.11)
    A = np.pi / 4 * (NA_FOCAL_MM / NA_FNUMBER_NOMINAL / 1000) ** 2
    nph = F * w * 1e-9 / (H * C)                                  # photons s-1 m-2 nm-1
    registrable = A * t_s * np.sum(nph * opt * flt * vid)
    optics_only = A * t_s * np.sum(nph * opt * flt)
    eff_wl = np.sum(w * S * opt * flt * vid) / np.sum(S * opt * flt * vid)
    return dict(photons_registrable=float(registrable), photons_through_optics_350_650nm=float(optics_only),
                effective_wavelength_nm=float(eff_wl), aperture_area_m2=A)

# Independent prior for Earth: Robinson (2025, PSJ) "Inferring and Interpreting the Visual Geometric Albedo and
# Phase Function of Earth": p_B(0.4-0.5um)=0.277, p_V(0.5-0.6um)=0.226; phase function = Henyey-Greenstein
# ratio P_HG(180-a; g)/P_HG(180; g) with g = -0.33 (their eq. 11 fit). Violet uses p_B (no violet value given).
ROBINSON_P = {"VIOLET": 0.277, "BLUE": 0.277, "GREEN": 0.226}
def hg_phase(alpha_deg, g=-0.33):
    th = np.radians(180.0 - alpha_deg)
    P = lambda c: (1 - g * g) / (1 + g * g - 2 * g * c) ** 1.5
    return P(np.cos(th)) / P(-1.0)

def jupiter_V(r, d, a):
    x = a / 180.0
    return 5 * np.log10(r * d) - 9.428 - 2.5 * np.log10(1 - 1.507*x - 0.363*x**2 - 0.062*x**3 + 2.809*x**4 - 1.876*x**5)

def body_geometry(target, scet):
    for k in ["naif0012.tls", "pck00011.tpc", "de440s.bsp", "Voyager_1.a54206u_V0.2_merged.bsp"]:
        sp.furnsh(str(KERNELS / k))
    et = sp.str2et(scet.replace("T", " ").rstrip("Z") + " UTC")
    name = target if target == "EARTH" else target + " BARYCENTER"
    p, lt = sp.spkpos(name, et, "J2000", "CN+S", "-31")
    ps = sp.spkpos("SUN", et - lt, "J2000", "CN", name)[0]
    phase = np.degrees(sp.vsep(-p, ps))
    return np.linalg.norm(p) / AU_KM, np.linalg.norm(ps) / AU_KM, phase

def main():
    rng = np.random.default_rng(1990_02_14)
    bad0 = blemish_mask()
    det = json.load(open(RESULTS / "earth_detection.json"))
    geo = json.load(open(RESULTS / "geometry.json"))["primary"]
    out = {"earth": {}, "jupiter_check": {}}
    Rmean_km = 6371.0
    for s, info in EARTH_FRAMES.items():
        img, lab = read_vicar(frame_path(s)); r = residual(img)
        bad = bad0 | spike_mask(r)
        c = det[s]["candidates"][0]
        slope, icpt = ray_slope(img)
        ph = aperture_photometry(img, c["line"], c["sample"], bad, rng, along_ray=slope)
        ph["ray_slope_dx_dy"] = slope; ph["offset_from_ray_centre_px"] = c["sample"] - (slope * c["line"] + icpt)
        g = geo[s]; t = info["exp_s"]; f = info["filter"]
        dn = ph["curve_of_growth"][ADOPTED_R] - ph["empty_aperture_bias"][ADOPTED_R]
        sdn = ph["empty_aperture_sigma"][ADOPTED_R]
        k = (g["earth_sun_distance_au"] / OMEGA0_REF_AU) ** 2 * NA_PIXEL_RAD ** 2 / (OMEGA0_5p2AU[f] * t)
        X = dn * k
        disk = np.pi * (Rmean_km / g["distance_km"]) ** 2
        bp = band_photons(f, X, g["earth_sun_distance_au"], t)
        prior = ROBINSON_P[f] * hg_phase(g["phase_angle_deg"])
        out["earth"][s] = dict(pPhi_prior_Robinson2025=prior, filter=f, exposure_s=t, photometry=ph, dDN=dn, dDN_sigma=sdn, snr=dn / sdn,
                               X_sr=X, X_sigma_sr=sdn * k, pPhi=X / disk, pPhi_sigma=sdn * k / disk,
                               **bp, photons_registrable_sigma_stat=bp["photons_registrable"] * sdn / dn)
        print(f"Earth {f:6s} pos ({ph['line']:.1f},{ph['sample']:.1f})  dDN(r={ADOPTED_R})={dn:5.1f}+-{sdn:4.1f} "
              f"pPhi={X/disk:.3f}+-{sdn*k/disk:.3f} (prior {prior:.3f})  photons_registrable={bp['photons_registrable']:.3e}  "
              f"CoG-bias={ {k2: round(v - ph['empty_aperture_bias'][k2],1) for k2, v in ph['curve_of_growth'].items()} } "
              f"noise={ {k2: round(v,1) for k2, v in ph['empty_aperture_sigma'].items()} } ray-offset={ph['offset_from_ray_centre_px']:.1f}")
    # ---- Jupiter: same pipeline, compare with Mallama & Hilton (2018) V magnitude (eq. 9, Mayorga et al. 2016) ----
    for s, f in JUPITER_FRAMES.items():
        p = FRAMES / f"VGR_1223-MAMQTV-{s[:6]}-DATA-{s}.vic"
        img, lab = read_vicar(p); r = residual(img); bad = bad0 | spike_mask(r)
        rr = np.where(bad, 0, r); s3 = nd.uniform_filter(rr, 5) * 25
        y, x = np.unravel_index(np.argmax(s3), s3.shape)
        ph = aperture_photometry(img, int(y), int(x), bad, rng)
        t = float(lab["EXPOSURE_DURATION"]) / 1000
        d, rs, a = body_geometry("JUPITER", lab["CHRONOS_SCET_V_1_4"])
        cog = ph["curve_of_growth"]; dn = cog[6] - ph["empty_aperture_bias"][6]
        X = dn * (rs / OMEGA0_REF_AU) ** 2 * NA_PIXEL_RAD ** 2 / (OMEGA0_5p2AU[f] * t)
        V = jupiter_V(rs, d, a); Xpred_V = np.pi * rs ** 2 * 10 ** (-0.4 * (V - V_SUN))
        out["jupiter_check"][s] = dict(filter=f, exposure_s=t, line=ph["line"], sample=ph["sample"], dDN_r6=dn,
                                       dDN_sigma=ph["empty_aperture_sigma"][6], X_measured_sr=X,
                                       X_predicted_from_V_sr=Xpred_V, ratio_measured_over_V_prediction=X / Xpred_V,
                                       distance_au=d, sun_distance_au=rs, phase_deg=a, V_mag=V,
                                       curve_of_growth=cog)
        print(f"Jupiter {f:6s} ({ph['line']:.0f},{ph['sample']:.0f}) phase {a:.1f}  dDN(r=6)={dn:.0f}  "
              f"measured/predicted(V) = {X/Xpred_V:.3f}   CoG={ {k2: round(v) for k2, v in cog.items()} }")
    save_json(out, "photometry.json")

if __name__ == "__main__":
    main()
