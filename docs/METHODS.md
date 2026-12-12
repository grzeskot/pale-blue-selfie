# Pale Blue Selfie: methods, data and results

Status: draft v0.1 (2026-12-12), produced by the "astrophysicist" step of the project. This document describes
every step, input and assumption needed to reproduce the numbers independently. It is meant to be checked by
an independent technical reviewer before anything is published.

All numbers below are produced by the code in `analysis/` (run `python analysis/run_all.py`) and stored in
`results/*.json`. Where this text and the JSON files disagree, the JSON files are authoritative.

---

## 0. Results at a glance

| Quantity | Value | Section |
|---|---|---|
| Exposure times (spacecraft clock, UTC) | violet 04:48:33.4, green 04:51:45.4, blue 04:54:57.4 on 1990-02-14 | 2 |
| Moment the recorded light left Earth | 1990-02-13 23:11:55 to 23:18:19 UTC (light time 5 h 36.6 min) | 3 |
| Voyager 1 to Earth distance | 40.477 AU = 6.0553 billion km | 3 |
| Sun–Earth angular separation seen from Voyager | 1.390° | 3 |
| Phase angle (Sun–Earth–Voyager) | 82.54° | 3 |
| Fraction of Earth's disk that was sunlit | 56.5 % (a slightly gibbous "half Earth", not a thin crescent) | 3, 10 |
| Angular diameter of Earth | 0.434 arcsec = 0.231 pixel (sunlit part ≈ 0.13 pixel wide) | 3 |
| Point on Earth at the centre of the view (sub-spacecraft point) | 11.23° N, 116.09° E (violet frame); 115.29° E (green); 114.49° E (blue) | 3 |
| Same point, local solar time | 06:42 (just after sunrise), South China Sea west of Palawan | 3 |
| Sub-solar point at the same moment | 13.19° S, 164.43° W (violet frame) | 3 |
| Earth's position in the raw frames (line, sample) | violet (449.4, 288.6), green (301.1, 307.8), blue (419.5, 391.2) | 4 |
| Earth's signal above background | violet 42.6 ± 10.8 DN, green 18.0 ± 5.6 DN, blue 26.6 ± 7.8 DN | 5 |
| Disk-integrated reflectance p·Φ(82.5°) | violet 0.099 ± 0.025, green 0.071 ± 0.022, blue 0.076 ± 0.022 | 5 |
| Photons from Earth that reached the camera's sensor | violet 1.8 × 10⁵, green 3.8 × 10⁵, blue 2.1 × 10⁵; total ≈ 7.7 × 10⁵ (±30 % stat., ±20 % syst.) | 6 |
| Probability that a given person on the sunlit side facing Voyager is "in the picture" (outdoors, clear sky), averaged over people | 1.2 × 10⁻¹⁰ (68 % range 0.65–2.2 × 10⁻¹⁰), i.e. about 1 in 8 billion | 8 |
| Same, averaged over area of the sunlit visible side | 3.5 × 10⁻¹⁰ (68 %: 2.0–5.5 × 10⁻¹⁰) | 8 |
| Best case (one person, ideal geometry) | ≈ 9 × 10⁻¹⁰ (about 1 in 1.1 billion) | 8 |
| People on the "good side" in 1990 | 1.05 billion (of 5.32 billion) | 8 |
| Expected number of people in the picture, if all were outdoors under clear sky | 0.13 (68 %: 0.07–0.24) | 8 |
| Same, with realistic outdoor fraction and clouds | ≈ 0.01 (68 %: 0.004–0.025), i.e. about a 1 % chance that anybody at all is in it | 8 |

---

## 1. Data and software

All primary data are public. `analysis/fetch_data.py` downloads them and verifies SHA-256 checksums against
`data/checksums.sha256`.

| Data | Source | Used for |
|---|---|---|
| Raw narrow-angle (NA) frames 055590.004 / .006 / .007 (Earth), .008–.010 (Venus), 055580.024, 055590.001/.002 (Jupiter) | NASA PDS Imaging Node, PDART bundle `urn:nasa:pds:wenkert_pdart16_vgr_rav1ciun` ("Restoring and Archiving Voyager 1 Cruise Images of Uranus and Neptune", JPL D-110368), collection `data_qedr`, files `VGR_1223-MAMQTV-0555x0-DATA-0555x0.0nn.vic`. Originals: `pds-imaging.jpl.nasa.gov/data/voyager/qedr/VGR_1223/MAMQTV/055590/DATA/` | Locating and measuring Earth |
| Documentation of those frames | Same bundle, SIS `VGR_RAV1CIUN_SIS_1.0_20240106b_nomarks.pdf`, Appendix E (list of all "Family Portrait" frames with FDS, filter, exposure) | Frame identification |
| Voyager 1 trajectory | NAIF SPK `Voyager_1.a54206u_V0.2_merged.bsp` (primary), `vgr1.x2100.bsp` (alternate) | Geometry |
| Planetary ephemeris, time, Earth orientation | NAIF `de440s.bsp`, `naif0012.tls`, `pck00011.tpc`, `earth_620120_260806.bpc` (high-precision ITRF93 orientation) | Geometry |
| NA camera instrument kernel | NAIF `vg1_issna_v02.ti` | Reference |
| Independent ephemeris | JPL Horizons API (trajectory `VOYAGER_1_ST+REFIT2022_M`), raw answers in `results/horizons_raw_*.txt` | Cross-check |
| Camera calibration | Danielson, G. E. et al. (1981), "Radiometric performance of the Voyager cameras", JGR 86, 8683–8689, Tables 1, 2, 4 (copy in the PDART bundle) | DN → reflectance, throughput |
| Solar spectrum | ASTM G173-03 extraterrestrial (AM0) spectrum, as shipped with `pvlib` | Photon counts |
| Earth albedo prior | Robinson, T. D. (2025), "Inferring and Interpreting the Visual Geometric Albedo and Phase Function of Earth", PSJ (arXiv 2507.22258) | Independent check |
| Jupiter brightness | Mallama, A. & Hilton, J. L. (2018), "Computing apparent planetary magnitudes for The Astronomical Almanac", Astronomy and Computing 25, 10 (eq. 9, based on Mayorga et al. 2016, AJ 152, 209); V☉ = −26.76 (Willmer 2018, ApJS 236, 47) | Calibration check |
| Clouds on 1990-02-13/14 | NOAA CDR GridSat-B1 v02r01, 21 UTC and 00 UTC (Knapp et al. 2011, BAMS 92, 1501), AWS `noaa-cdr-gridsat-b1-pds` | Rendering only |
| Population in 1990 | GHS-POP R2023A, epoch 1990, 30 arcsec, WGS84 (European Commission JRC, CC BY 4.0) | Population weighting |
| Coastlines, surface texture | Natural Earth (public domain), via `cartopy` | Rendering only |

Software: Python 3.13, NAIF CSPICE N0067 via SpiceyPy 8.4, NumPy, SciPy, Matplotlib, pvlib, cartopy, netCDF4,
rasterio (exact versions in `requirements-lock.txt`).

## 2. Which frames, and when

The Pale Blue Dot is a colour composite of three NA frames (SIS Appendix E; VICAR labels of the files):

| File | Target | Filter | Exposure | FDS count | SCET (UTC at spacecraft) |
|---|---|---|---|---|---|
| 055590.004 | EARTH | 1 VIOLET | 0.720 s | 22726.19 | 1990-02-14T04:48:33.420 |
| 055590.006 | EARTH | 5 GREEN | 0.720 s | 22726.23 | 1990-02-14T04:51:45.420 |
| 055590.007 | EARTH | 2 BLUE | 0.480 s | 22726.27 | 1990-02-14T04:54:57.420 |

* SCET is reconstructed from the FDS count with NAIF `chronos` for FDS epoch 4 (`CHRONOS_SCET_V_1_4` in the
  labels). The FDS clock has 48 s resolution in its minor field; a 48 s error would move the sub-spacecraft
  longitude by 0.2°, which is negligible for every result here. The Earth Received Time in the label
  (1990-03-28, the frames were stored on the tape recorder and played back later) confirms epoch 4.
* Note: some secondary sources (e.g. Wikipedia) list blue 0.72 s and green 0.48 s. The telemetry labels and
  the PDS documentation say green 0.72 s and blue 0.48 s; we use the labels.

## 3. Geometry (`geometry.py`, `horizons_check.py`)

For each frame time `et`, with aberration-corrected states (`CN+S`, i.e. light time and stellar aberration):

* Earth as seen from Voyager 1: `spkpos('EARTH', et, 'J2000', 'CN+S', '-31')`.
* Light left Earth at `et − lt` (lt = 5.6106 h).
* Phase angle: `phaseq(et, 'EARTH', 'SUN', '-31', 'CN+S')`. Illuminated fraction = (1 + cos α)/2.
* Sub-spacecraft point: `subpnt` on the Earth ellipsoid in ITRF93 (high-precision Earth orientation), two
  conventions reported: "near point" (point whose surface normal points at Voyager; geodetic latitude 11.234°)
  and "intercept" (line from Earth's centre; geodetic latitude 11.308°, geocentric 11.234°). They differ by
  0.07° only because Earth is not a sphere. Longitudes are identical.
* Sub-solar point: `subslr` at the emission epoch.

Cross-checks:

| Check | Max difference |
|---|---|
| Primary vs alternate NAIF trajectory file | 18 km in distance; 0.00001° in sub-spacecraft longitude |
| SPICE vs JPL Horizons (independent trajectory fit REFIT2022) | 18 km in distance; 0.0008° in sub-spacecraft longitude; 0.00002° in latitude; 0.00005° in phase |
| Our Uranus/Neptune phase angles for the same session vs SIS Table 3-3/3-4 | 106.68° vs 106.686°; 82.68° vs 82.677° |

Earth rotates 0.8° in longitude between consecutive frames, so the "centre point" is a short arc from
116.09° E to 114.49° E at 11.23° N. For one representative point we quote the violet (first) frame.

## 4. Finding Earth in the raw frames (`locate_earth.py`)

There is no attitude (C-kernel) for this sequence, so Earth's pixel position cannot be predicted; it has to be
found in the data. Earth (0.23 px) is an unresolved point spread by the optics and vidicon over a few pixels.

Algorithm (applied identically to each frame, with no prior position):

1. residual = raw DN − 9×9 running median (removes bias, dark current, the scattered-sunlight rays and gradients;
   so no dark-frame subtraction is needed for a point source);
2. mask detector blemishes: pixels with residual > 4 DN in any of the three Venus frames taken 3–10 minutes later
   with the same camera, dilated by 1 px;
3. reject telemetry bit errors: bright runs confined to one image line (pixel > 15 DN whose brightest neighbour in
   the adjacent lines is < 20 % of it), extended ±3 px along the line;
4. statistic = residual summed in 3×3 px; must contain ≥ 3 pixels ≥ 2 DN; ranked by statistic / robust σ.

Result: the top-ranked source in each frame (S/N 12.1 violet, 6.1 green, 8.1 blue; next candidates 8.4*, 5.4, 5.4)
is identified as Earth. *The second violet candidate (726, 315) sits at the same detector pixel in the violet and
green frames and weakly in the Venus and Mars frames, so it is a detector feature, not a celestial source.

Independent evidence that these three sources are Earth:

* **They lie on the scattered-light ray.** NASA's caption of PIA00452 says Earth "lies right in the center of one
  of the scattered light rays". In each frame we fitted the centre line of the brightest ray independently; the
  three sources are −3.3, +3.1 and +2.6 px from it. A random position would be that close with probability
  ≈ 1 % per frame.
* **The pointing drift is consistent.** Between frames the rays (which are tied to the Sun's direction, i.e. to
  the sky) and the sources move together: violet → green shift is almost exactly along the ray, violet → blue
  shifts the ray and the source by ≈ 100 px across it.
* **The brightness ratios match Earth.** See section 5: the measured reflectance in all three filters agrees with
  an independent model of Earth's brightness within 1σ.
* **The shape is a point spread function**, extended over 2–3 lines, unlike the single-line bit errors.

Figure: `figures/earth_detection.png`.

## 5. Photometry and calibration (`photometry.py`)

**Aperture photometry.** Circular aperture radius 3 px around the centroid; background = plane fitted (3σ
clipped) to an annulus 8–15 px. Because Earth sits on the peaked profile of the scattered-light ray, a plane
fit slightly mis-estimates the background. We therefore measure the same quantity at 150 source-free positions
on the same ray (same offset from its centre line, 20–300 px away along it) in the same frame: their median is
subtracted as a bias and their robust scatter is the 1σ uncertainty ("empty-aperture method", which includes
read noise, DN quantisation and background structure). After this correction the curve of growth is flat from
r = 2 to 5 px, so no aperture correction is applied (Jupiter, slightly extended, has 94–100 % of its light inside
r = 3 px).

**Calibration** (Danielson et al. 1981, eq. 6, Table 2, Voyager 1 NA):
`I/F = ΔDN / (ω₀ t) × (r☉ / 5.2 AU)²`, with ω₀ = 515.63 (violet), 628.75 (blue), 304.99 (green) DN s⁻¹,
t = exposure, r☉ = 0.98749 AU (Earth–Sun). Summing over the aperture and multiplying by the pixel solid angle
(9.12 µrad)² gives X = Σ(I/F)Ω [sr]; dividing by the solid angle of Earth's disk π(R/Δ)² (R = 6371 km) gives
the disk-integrated reflectance p·Φ(α).

**Calibration check with Jupiter (same camera, same session, 20 min earlier).** Same pipeline, compared with
Jupiter's V magnitude at phase 43.2° (Mallama & Hilton 2018, eq. 9): measured/predicted = 1.17 in the green
filter (closest to V). Blue (0.98) and violet (0.65) are lower as expected, because Jupiter is redder than the
Sun (its albedo falls towards the violet). We adopt a ±20 % systematic calibration uncertainty.

**Comparison with an independent prior for Earth.** Robinson (2025) fitted Earth's geometric albedo (p_B = 0.277,
p_V = 0.226) and phase function (Henyey–Greenstein, g = −0.33) to spacecraft observations. At α = 82.54° this
predicts p·Φ = 0.080 (violet, using p_B), 0.080 (blue), 0.066 (green). Measured: 0.099 ± 0.025, 0.076 ± 0.022,
0.071 ± 0.022. All three agree within 1σ. Figure: `figures/photometry_vs_prior.png`.

## 6. Photons (`photometry.py`, function `band_photons`)

Photons from Earth that passed the telescope optics and the filter and reached the vidicon in one exposure:

N = t · A · ∫ (X/π) · E☉(λ)/r☉² · λ/(hc) · τ_opt(λ) · τ_filt(λ) dλ, for 350–650 nm (the vidicon's sensitive range)

* A = π/4 · (f/8.5)² = 0.02454 m² (f = 1502.38 mm, nominal f/8.5). Consistency: f/8.5 combined with the "optics"
  transmission column (≈ 0.49 at 500 nm) reproduces the measured T-number 12.11 (8.5/√0.49 = 12.1).
* τ_opt, τ_filt: Danielson et al. (1981), Table 4 (Voyager 1 NA; green = "Green 1").
* E☉(λ): ASTM G173-03 AM0. Reflectance is assumed flat within each filter band.

Result: violet 1.77 × 10⁵, green 3.82 × 10⁵, blue 2.12 × 10⁵ photons; total ≈ 7.7 × 10⁵.

What "recorded" means: these photons reached the light-sensitive surface. The fraction converted into signal
(the vidicon's absolute quantum efficiency) is not given in the sources used; Table 4 gives only relative
sensitivity. All probabilities below are therefore for "a photon that reached the sensor"; a probability for
"a photon that produced signal" is lower by the (unknown, < 1) quantum efficiency.

## 7. What Earth looked like (`render_earth.py`)

The rendering uses exactly the SPICE geometry of the violet frame (sub-spacecraft point, Sun direction, Earth
orientation), a Natural Earth surface map, and real cloud cover from GridSat-B1 11 µm brightness temperature
(linear time interpolation between 21 and 00 UTC to 23:12 UTC; cloud opacity = clip((283 K − Tb)/45 K, 0, 1)).
The image is drawn with Earth's north up; the actual roll of the camera is unknown (no C-kernel), so the
rendering is not rotated to match the frame. It is an illustration, not a measurement: surface colours,
haze and the IR-to-cloud mapping are approximate. Figure: `figures/earth_from_voyager.png`.

What it shows: the sunlit part (56.5 %) covers the western Pacific, Japan, the Philippines, eastern Indonesia,
Papua New Guinea and Australia; the sunrise line runs through eastern China (Shanghai: Sun 6.5° high; Beijing:
still before sunrise, −0.4°), Hong Kong (2.8°) and Java (Jakarta 2.6°). Local date in East Asia was Wednesday,
14 February 1990 (morning).

## 8. Probability that a given person is in the picture (`probability.py`)

**Question.** For a person on the part of Earth that was both sunlit and facing Voyager ("the good side"),
what is the probability that at least one photon of sunlight reflected by that person reached the sensor in
the three Pale Blue Dot exposures?

**Model.**

* Person = standing vertical Lambertian cylinder (height h, radius r) plus a horizontal Lambertian top (head and
  shoulders, area a_top), albedo ρ. Radiant intensity towards Voyager:
  I = ρ E☉/π · [ h r sin z₀ sin z · G(Δφ) + a_top cos z₀ cos z ], with G(Δφ) = [(π − Δφ) cos Δφ + sin Δφ]/2,
  z₀, z = solar and spacecraft zenith angles, Δφ = their azimuth difference (G is the exact integral of
  cos·cos over the part of the cylinder that is both lit and seen).
* Atmosphere: direct transmission along both slant paths, T = exp(−τ(λ) [m(z₀) + m(z)]); Rayleigh τ from
  Bodhaine et al. (1999, eq. 30), aerosol τ_a(550 nm) (λ/550)^−1.3; air mass m from Kasten & Young (1989).
  Diffuse skylight illuminating the person is neglected (this underestimates the result near sunrise by up to
  ~×2).
* Expected photons from the person in frame k: λ_k = t_k A ∫ Φ☉(λ) T τ_opt τ_filt,k dλ · (I/E☉) / Δ², with Φ☉
  the AM0 photon irradiance at Earth. λ = Σ_k λ_k (all three frames). P = 1 − exp(−λ) ≈ λ (Poisson).
* Grid 0.5° × 0.5°, evaluated with the exact geometry of each frame.

Note that λ does not depend on how bright Earth was measured to be: a brighter Earth means both more photons
and a smaller share per person. The Earth photometry (sections 5–6) validates the photon budget; it is not an
input to λ. `crosscheck_ratio.py` recomputes λ for four cities through the measured Earth photons ×
(person intensity / Earth intensity); the two implementations agree to 5–12 % (the difference is the
effective-wavelength shortcut of the check).

**Nominal parameters:** ρ = 0.30, h = 1.65 m, r = 0.15 m, a_top = 0.10 m², τ_a = 0.10.
**Monte Carlo (400 draws):** ρ ∈ U(0.10, 0.50), h ∈ U(1.50, 1.80) m, r ∈ U(0.12, 0.18) m, a_top ∈ U(0.07, 0.15) m²,
τ_a ∈ U(0.05, 0.30), throughput × N(1, 0.05).

**Results** (medians, 68 % ranges):

| | Value |
|---|---|
| Good side: share of Earth's surface | 27.1 % |
| People living there in 1990 (GHS-POP) | 1.05 × 10⁹ (world total in the grid: 5.32 × 10⁹, consistent with the UN estimate 5.3 × 10⁹) |
| P per person, averaged over the good side's area | 3.5 × 10⁻¹⁰ (2.0–5.5 × 10⁻¹⁰) |
| P per person, averaged over people | 1.2 × 10⁻¹⁰ (0.65–2.2 × 10⁻¹⁰), ≈ 1 in 8 billion |
| Highest P anywhere | 9 × 10⁻¹⁰ (North Pacific; best inhabited cell: Tasmania, 8.5 × 10⁻¹⁰) |
| Examples (nominal) | Sydney 7.6 × 10⁻¹⁰, Perth 6.9 × 10⁻¹⁰, Tokyo 5.9 × 10⁻¹⁰, Shanghai 2.3 × 10⁻¹⁰, Manila 1.6 × 10⁻¹⁰, Jakarta 0.8 × 10⁻¹⁰, Hong Kong 0.6 × 10⁻¹⁰ |
| Expected number of people in the picture, everyone outdoors, clear sky | 0.13 (0.07–0.24) |
| Same, realistic: fraction outdoors U(0.05, 0.30); clear fraction U(0.3, 0.7), cloud transmission U(0.2, 0.5) each way | 0.011 (0.004–0.025) |

The population-weighted mean is lower than the area mean because most people on the good side lived close to
the sunrise line (eastern China, Java, the Philippines), where the Sun was low and the light passed through a
lot of air. Manila is low despite Voyager being almost overhead, because a standing person seen from directly
above shows only head and shoulders.

Figure: `figures/probability_map.png`.

## 9. Uncertainty budget and limitations

| Source | Effect | Treatment |
|---|---|---|
| Photometric noise | ±25–31 % per frame | Empty-aperture method |
| Absolute calibration (1981 factors applied in 1990, low-signal vidicon linearity) | ±20 % | Jupiter check (green +17 %) |
| Earth identification | low risk | Four independent tests (section 4) |
| Optics and filter transmission, aperture | ±5 % | In Monte Carlo |
| Vidicon absolute quantum efficiency | unknown factor < 1 | Stated; probabilities are "reached the sensor" |
| Person model (albedo, size, posture) | ×2–3 | Monte Carlo |
| Aerosols | ±30 % at low Sun | Monte Carlo |
| Diffuse skylight, ground reflections, multiple scattering | underestimate up to ×2 near sunrise | Not modelled |
| Outdoor fraction, clouds | ×10–100 | Separate "realistic" line only |
| Frame timing (48 s FDS resolution) | 0.2° in longitude | Negligible |
| Camera roll unknown | Rendering orientation only | Stated |

## 10. Corrections to commonly quoted facts

* "Earth was a crescent only 0.12 pixel in size" (NASA PIA00452 caption): the phase angle was 82.5°, so Earth was
  56.5 % lit, slightly more than half, like the Moon a day after first quarter, not a crescent. Earth's disk was
  0.231 px across; the sunlit part was about 0.13 px wide, which matches "0.12 pixel".
* Exposure times: violet 0.72 s, green 0.72 s, blue 0.48 s (telemetry labels), not blue 0.72 / green 0.48.
* The Pale Blue Dot photons left Earth on 13 February 1990 at 23:12–23:18 UTC (14 February, morning, local time in
  East Asia), not at 04:48 UTC, which is when they reached Voyager.

## 11. Reproducing

```
pip install -r requirements.txt
python analysis/run_all.py          # downloads ~600 MB (mostly the population grid), ~3 min
```
Outputs: `results/*.json`, `figures/*.png`. Random seeds are fixed.

## References

* Bodhaine, B. A. et al. (1999), J. Atmos. Oceanic Technol. 16, 1854.
* Danielson, G. E. et al. (1981), J. Geophys. Res. 86(A10), 8683.
* Kasten, F. & Young, A. T. (1989), Appl. Opt. 28, 4735.
* Knapp, K. R. et al. (2011), Bull. Amer. Meteor. Soc. 92, 1501 (GridSat-B1).
* Mallama, A. & Hilton, J. L. (2018), Astronomy and Computing 25, 10; arXiv:1808.01973.
* Mayorga, L. C. et al. (2016), AJ 152, 209.
* Robinson, T. D. (2025), Planet. Sci. J., arXiv:2507.22258.
* Schiavina, M. et al. (2023), GHS-POP R2023A, European Commission JRC.
* Wenkert, D. et al. (2023), PDS4 bundle urn:nasa:pds:wenkert_pdart16_vgr_rav1ciun; SIS JPL D-110368.
* Willmer, C. N. A. (2018), ApJS 236, 47.
* Acton, C. H. (1996), Planet. Space Sci. 44, 65 (SPICE).
* NASA/JPL Photojournal PIA00452, PIA23645.
