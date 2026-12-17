# Pale Blue Selfie: what Voyager 1 actually saw of Earth on 14 February 1990, and the chance that you were in the picture

*Technical write-up, version 1.0-draft (2026-12-12). Based on analysis v0.2.1 (commit `c2ff4d5`; numerical results
identical to v0.2, approved by an independent technical review). Every number in this text comes from the files in `results/` produced by
`analysis/run_all.py`; where this text and those files disagree, the files are authoritative.*

*Authors: Grzegorz Kot and the Pale Blue Selfie contributors, with AI assistance (Anthropic Claude); see "Contributions
and AI disclosure" at the end.*

---

## Abstract

On 14 February 1990 Voyager 1 photographed Earth from 40.48 AU as part of the Solar System "Family Portrait". The
resulting colour composite, the Pale Blue Dot, is one of the most widely reproduced images in astronomy, yet several
of its basic facts are quoted inconsistently. We re-analyse the three raw narrow-angle frames from the NASA Planetary
Data System together with NAIF SPICE geometry and answer four questions. (1) **Appearance.** Earth was seen at a
phase angle of 82.54°, so 56.5 % of its disk was sunlit: a slightly gibbous "half Earth", as JPL Horizons also reports, not the
crescent described in the 1990 press caption. Its disk was 0.231 pixel across. We render its appearance from the exact geometry and the real
cloud field of that hour. (2) **Centre point.** The sub-spacecraft point at the first (violet) exposure was
11.31° N, 116.09° E (geodetic), in the South China Sea west of Palawan, at 06:42 local solar time. The light recorded
left Earth on 13 February 1990 at 23:11:55 UTC. (3) **Light.** Earth is detected in each frame at a photometric
significance of 3.2–3.9σ. Its disk-integrated reflectance agrees with an independent model of Earth's phase curve
within 1σ in all three filters. We estimate that **at most about 470,000 photons** from Earth (an upper bound,
because the absolute quantum efficiency of the vidicon is not known) could be registered by the camera in the three
exposures. (4) **Probability.** For a person standing outdoors under a clear sky on the part of Earth that was both
sunlit and facing Voyager, the probability that at least one registered photon had been reflected by that person is
about **1 in 18 billion** (68 % range: 1 in 9 to 1 in 34 billion), averaged over the 1.05 billion people living
there. With the real cloud cover and a realistic share of people outdoors, the chance that **anybody at all** is "in"
the Pale Blue Dot is about **0.5 %**. The whole analysis, including raw data checksums, code and an independent
review, is open source.

---

## 1. Introduction

On 14 February 1990, at the suggestion of Carl Sagan, Voyager 1 turned its cameras back towards the Sun and took 60
frames of six planets: the Family Portrait. The narrow-angle (NA) frames of Earth became known as the Pale Blue Dot,
after Sagan's 1994 book of that title [Sagan 1994]. NASA released the composite as PIA00452 and a reprocessed version
for its 30th anniversary as PIA23645 [NASA PIA00452; NASA PIA23645].

The image is usually discussed as a symbol. As a measurement it is also unusual: it is widely described as the most distant
photograph of Earth ever taken, and Earth in it is unresolved. This makes it
possible to ask a quantitative and slightly playful question: **was any particular person "in" the Pale Blue Dot?**
Since Earth was smaller than a pixel, nobody is visible. But each photon that the camera registered had been
reflected by something: cloud, ocean, land, or, possibly, a person. We define "being in the picture" as having
reflected at least one of the photons from Earth that the camera could register, and we estimate that probability.

Answering this requires four steps, which are also the structure of this paper: the exact viewing geometry
(section 4), the detection of Earth in the raw frames (section 5), the calibrated amount of light (section 6), and a
radiative model of a person (section 7). We pay attention to verification: earlier attempts by the project's author
with several AI systems gave inconsistent results, and we found that at least one widely used input (the time
stamp in the PDS4 labels) is wrong. Every step was therefore cross-checked with independent data or code, and the
whole analysis was recomputed by an independent reviewer (section 9).

## 2. Data

All data are public. `analysis/fetch_data.py` downloads them and verifies them against
`data/checksums.sha256`.

| Data | Source | Used for |
|---|---|---|
| Raw NA frames 055590.004, .006, .007 (Earth); .008–.010 (Venus); 055580.024, 055590.001/.002 (Jupiter) | NASA PDS Imaging Node, PDART bundle `urn:nasa:pds:wenkert_pdart16_vgr_rav1ciun` [Wenkert et al. 2023], collection `data_qedr`; originals under `pds-imaging.jpl.nasa.gov/data/voyager/qedr/VGR_1223/MAMQTV/055590/DATA/` | Detection and photometry |
| Frame list of the Family Portrait | Same bundle, Software Interface Specification JPL D-110368, Appendix E | Frame identification |
| Voyager 1 trajectory | NAIF SPK `Voyager_1.a54206u_V0.2_merged.bsp` (primary), `vgr1.x2100.bsp` (check) | Geometry |
| Planets, time, Earth orientation | NAIF `de440s.bsp`, `naif0012.tls`, `pck00011.tpc`, `earth_620120_260806.bpc` | Geometry |
| Independent ephemeris | JPL Horizons, trajectory `VOYAGER_1_ST+REFIT2022_M` (raw answers in `results/horizons_raw_*.txt`) | Cross-check |
| Camera calibration and spectral response | Danielson et al. (1981), Tables 1, 2, 4 | Calibration, photon budget |
| Solar spectrum | ASTM G173-03 extraterrestrial (AM0) | Photon budget |
| Earth phase curve (prior) | Robinson (2026) | Independent check |
| Jupiter brightness | Mallama & Hilton (2018), eq. 9; Willmer (2018) | Calibration check |
| Clouds, 13/14 February 1990 | NOAA CDR GridSat-B1 [Knapp et al. 2011] | Rendering, realistic estimate |
| Population in 1990 | GHS-POP R2023A, 30″ [Schiavina et al. 2023] | Population weighting |

The three Earth frames are (VICAR telemetry labels; SIS Appendix E):

| File | Filter | Exposure | FDS count | Spacecraft event time (UTC) |
|---|---|---|---|---|
| 055590.004 | violet | 0.720 s | 22726.19 | 1990-02-14 04:48:33.42 |
| 055590.006 | green | 0.720 s | 22726.23 | 1990-02-14 04:51:45.42 |
| 055590.007 | blue | 0.480 s | 22726.27 | 1990-02-14 04:54:57.42 |

Two inputs that are easy to get wrong:

* **The PDS4 XML labels give the wrong time.** They list `start_date_time = 1979-10-02T17:36:47Z`, which is the FDS
  count converted with the wrong spacecraft-clock partition. The correct time is in the VICAR label
  (`CHRONOS_SCET_V_1_4`) and was confirmed to the millisecond with NAIF's Voyager clock kernel `vg100051.tsc`. Using
  the PDS4 time gives a completely different geometry (Voyager 1 was then between Jupiter and Saturn); this may
  explain some of the inconsistent results found elsewhere.
* **Exposure times.** Wikipedia's article on the Pale Blue Dot (accessed 2026-12-12) gives "blue, green and violet
  … exposure times of 0.72, 0.48 and 0.72 seconds respectively". The telemetry labels and the PDS documentation give
  green 0.72 s and blue 0.48 s. We use the labels.

## 3. Software and reproducibility

The pipeline is Python 3.13 with NAIF CSPICE N0067 through SpiceyPy [Acton 1996], NumPy, SciPy, pvlib, cartopy,
netCDF4 and rasterio (exact versions in `requirements-lock.txt`). `python analysis/run_all.py` downloads ~600 MB and
reproduces every result and figure in 3–15 minutes; random seeds are fixed. A clean re-run by the independent reviewer
reproduced all 740 numerical values and the probability map bit for bit. Detailed methods are in `docs/METHODS.md`;
this paper summarises them and gives the reasoning.

## 4. Geometry

For each exposure time we compute, with light-time and stellar-aberration corrections (SPICE `CN+S`), Earth's
position seen from Voyager 1, the phase angle Sun–Earth–Voyager, the sub-spacecraft point on the reference
ellipsoid (≈ WGS84) in the ITRF93 frame and the sub-solar point at the moment the light left Earth.

**Results (violet frame).**

| Quantity | Value |
|---|---|
| Distance Voyager 1–Earth | 40.477 AU = 6.0553 × 10⁹ km (3.76 billion miles) |
| Light travel time | 5 h 36.6 min; light left Earth 1990-02-13 23:11:55 UTC |
| Angular separation Sun–Earth seen from Voyager | 1.390° |
| Phase angle | 82.54° |
| Illuminated fraction of the disk, (1 + cos α)/2 | 56.5 % |
| Angular diameter of Earth | 0.434″ = 0.231 NA pixel |
| Voyager 1 heliocentric ecliptic latitude | 32.8° |
| Sub-spacecraft point | 11.31° N (geodetic; 11.23° geocentric), 116.09° E |
| Local solar time there | 06:42 |
| Sub-solar point | 13.19° S, 164.43° W |

Earth turned by 0.8° between consecutive frames, so the sub-spacecraft longitude was 116.09° E (violet), 115.29° E
(green) and 114.49° E (blue). The geodetic latitude is the one used on maps and by GPS and is also what JPL Horizons
reports; the geocentric latitude of the same spot is 0.07° smaller because Earth is flattened.

**Checks.** The two NAIF trajectories differ by 18 km in distance. SPICE and JPL Horizons, which uses an independent
trajectory fit, agree within 18 km in distance, 0.0008° in sub-spacecraft longitude and 0.00005° in phase angle. Our
phase angles of Uranus and Neptune for the same session reproduce the values tabulated in the SIS (106.68° vs 106.686°,
82.68° vs 82.677°). The FDS clock resolution of 48 s corresponds to at most 0.2° in longitude.

## 5. Finding Earth in the raw frames

No spacecraft attitude (C-kernel) exists for this sequence, so Earth's pixel position cannot be predicted and has to
be found in the data; the camera pointing also drifted by ~150 pixels between frames. Earth is a point source spread
by the optics and vidicon over a few pixels, sitting on one of the bright rays of scattered sunlight.

The same blind search is applied to each frame: subtract a 9 × 9 running median; mask detector blemishes identified
in three Venus frames taken minutes later with the same camera; reject single-line telemetry bit errors; sum the
residual in 3 × 3 pixels and rank candidates. In every frame the top-ranked source is identified as Earth: violet
(line 449.4, sample 288.6), green (301.1, 307.8), blue (419.5, 391.2) (Fig. 1).

The ranking statistic (12.1, 6.1 and 8.1) uses pixel noise only and overstates the significance. The **photometric
signal-to-noise ratio**, measured against the scatter of empty apertures placed on the same scattered-light ray, is
**3.9 (violet), 3.2 (green) and 3.4 (blue)**. No single frame is a strong detection on its own. The identification
rests on four independent tests together:

1. **Position on the ray.** NASA's caption notes that Earth lies "right in the center of one of the scattered light
   rays" [NASA PIA00452]. The three sources lie −3.3, +3.1 and +2.6 px from the fitted centre line of the brightest
   ray; a random position would be that close with a probability of about 1 % per frame.
2. **Consistent drift.** Between frames the source moves together with the ray pattern, which is fixed to the Sun's
   direction on the sky.
3. **Colour and brightness.** The measured reflectance in all three filters agrees with an independent model of Earth
   within 1σ (section 6).
4. **Shape.** The sources are spread over 2–3 image lines like the point-spread function, unlike bit errors.

The second-ranked violet candidate sits at the same detector pixel in other frames and is therefore a detector
feature, not a celestial source.

![Earth in the three raw frames](../figures/earth_detection.png)

*Figure 1. Earth in the raw violet, green and blue frames (`figures/earth_detection.png`).*

## 6. How much light from Earth

**Photometry.** We sum the signal in a 3-pixel-radius aperture, subtract a plane fitted to a surrounding annulus,
and correct the residual bias of this background model with 150 empty apertures placed along the same ray. Their
scatter gives the uncertainty. The net signals are 42.6 ± 10.8 DN (violet), 18.0 ± 5.6 DN (green) and
26.6 ± 7.8 DN (blue). A simpler median background changes green and blue by up to a factor of two; we use the
better-founded plane fit and note that the quoted errors roughly cover the difference.

**Calibration.** With the Voyager 1 NA calibration of Danielson et al. (1981, eq. 6, Table 2) the signals convert
to radiance factor I/F, and integrating over the aperture and dividing by Earth's solid angle gives the
disk-integrated reflectance p·Φ(α) at α = 82.54°:

| Filter | Measured p·Φ | Prior (Robinson 2026) |
|---|---|---|
| violet | 0.099 ± 0.025 | 0.080 |
| green | 0.071 ± 0.022 | 0.066 |
| blue | 0.076 ± 0.022 | 0.080 |

The prior combines the geometric albedos of Robinson (2026) (p_B = 0.277, p_V = 0.226) with the Henyey–Greenstein
phase function of that paper (g = −0.33). All three filters agree within 1σ; the slightly higher violet value is
expected because the violet filter (≈ 414 nm) is bluer than the B band, where Earth is brighter (Rayleigh
scattering). We tested the calibration on Jupiter, imaged by the same camera in the same
gain state twenty minutes earlier: in the green filter, closest to the V band, measured/predicted = 1.17 [Mallama &
Hilton 2018, whose Jupiter model is based on Mayorga et al. 2016]. We adopt a ±20 % systematic calibration uncertainty. Later corrections by the Voyager imaging team
(memos of 1986, 1989 and 1990 in the PDART bundle) lie within this range and were not applied.

![Measured reflectance vs prior](../figures/photometry_vs_prior.png)

*Figure 2. Measured disk-integrated reflectance of Earth in three filters compared with the independent prior.*

**Photon count.** The number of photons the camera could register in one exposure is

N = t · A · ∫ (X/π) · E☉(λ)/r☉² · λ/(hc) · τ_opt(λ) · τ_filt(λ) · S_vid(λ) dλ (350–650 nm),

where X is the measured reflectance times Earth's solid angle, A = 0.0245 m² the collecting area (f = 1502 mm,
f/8.5), E☉ the AM0 solar spectrum, and τ_opt, τ_filt and S_vid the optics transmission, filter transmission and
relative vidicon sensitivity from Danielson et al. (1981, Table 4). The result is

| Filter | Photons |
|---|---|
| violet | 1.63 × 10⁵ |
| green | 1.44 × 10⁵ |
| blue | 1.62 × 10⁵ |
| **total** | **≈ 4.7 × 10⁵** (±16 % statistical for the three-frame sum, ±25–31 % per frame; ±20 % systematic) |

**This is an upper bound.** S_vid is a relative sensitivity, normalised to 1 at its peak; the absolute quantum
efficiency of the vidicon (≤ 1) is not given in the sources we used. The number of photons that actually produced
signal is therefore *at most* about 470,000. For comparison, 7.7 × 10⁵ photons passed the optics and filters in
350–650 nm regardless of whether the detector responded to them; most of the difference is in the green filter,
which transmits mainly where the vidicon is weakly sensitive.

## 7. What Earth looked like

We render Earth from the exact SPICE geometry of the violet frame, with a Natural Earth surface map and the real
cloud field from GridSat-B1 11 µm brightness temperatures interpolated to 23:12 UTC (Fig. 3). The image is shown with
north up; the camera roll is unknown, so it is not rotated to match the frame. It is an illustration, not a
measurement.

The sunlit part of the visible disk covers the western Pacific, Japan, the Philippines, eastern Indonesia, Papua New
Guinea and Australia. The sunrise line runs through eastern China: the Sun was 6.5° above the horizon in Shanghai and
2.8° in Hong Kong, but had not yet risen in Beijing (−0.4°). In East Asia it was the morning of Wednesday,
14 February 1990.

![Earth as seen from Voyager 1](../figures/earth_from_voyager.png)

*Figure 3. Earth as Voyager 1 would have seen it if the camera had resolved it (`figures/earth_from_voyager.png`).*

## 8. The probability that a person is in the picture

### 8.1 Definition

Consider a person on the "good side": the part of Earth that was both sunlit and visible from Voyager. We ask for the
probability P that at least one of the photons registered by the camera in the three exposures had been reflected by
that person. If λ is the expected number of such photons, photon arrivals are Poissonian and
P = 1 − e^(−λ) ≈ λ.

### 8.2 Model

The person is a standing vertical Lambertian cylinder (height h, radius r) with a horizontal top surface (head and
shoulders, area a_top) and albedo ρ. Its radiant intensity towards Voyager is

I = ρ E☉/π · [ h r sin z₀ sin z · G(Δφ) + a_top cos z₀ cos z ],  G(Δφ) = [(π − Δφ) cos Δφ + sin Δφ] / 2,

where z₀ and z are the solar and spacecraft zenith angles and Δφ their azimuth difference; G is the exact integral
over the part of the cylinder that is both lit and seen. Sunlight on the way in and reflected light on the way out are
attenuated by Rayleigh scattering [Bodhaine et al. 1999] and aerosol (τ_a at 550 nm, Ångström exponent 1.3) along
the slant paths [Kasten & Young 1989]. λ is obtained by passing the person's photons through the same camera
throughput model as Earth's (section 6), on a 0.5° grid with the exact geometry of each frame, and summing the
three frames.

λ does not depend on Earth's measured brightness: a brighter Earth would mean more photons in total but a smaller
share per person. The measurement in section 6 tests the photon budget (through the Jupiter check and the
independent albedo prior); it is not an input to λ. As a code check, λ was recomputed for four cities by the
independent route "measured Earth photons × (person intensity / Earth intensity)"; the two routes agree within 4 %.

**Uncertainties** are propagated with 400 Monte Carlo draws: ρ ∈ U(0.10, 0.50), h ∈ U(1.50, 1.80) m,
r ∈ U(0.12, 0.18) m, a_top ∈ U(0.07, 0.15) m², τ_a ∈ U(0.05, 0.30), throughput × N(1, 0.05). Every value below is the
median of the draws with its 16–84 % (68 %) range.

**Population.** People are counted with GHS-POP for 1990. The grid totals 5.32 × 10⁹ people, consistent with the UN
estimate of 5.3 × 10⁹.

### 8.3 Results

| Quantity | Median (68 % range) |
|---|---|
| Good side, share of Earth's surface | 27.1 % |
| People living on the good side in 1990 | 1.05 × 10⁹ |
| P per person, averaged over people | 5.4 × 10⁻¹¹ (2.9 × 10⁻¹¹ – 1.1 × 10⁻¹⁰) ≈ **1 in 18 billion** (1 in 9 to 34 billion) |
| P per person, averaged over the area of the good side | 1.6 × 10⁻¹⁰ (0.9–2.7 × 10⁻¹⁰) ≈ 1 in 6 billion |
| Highest P anywhere | 3.4 × 10⁻¹⁰ (1.9–5.4 × 10⁻¹⁰), North Pacific near 39° N, 172° E |
| Highest P at an inhabited place | 3.3 × 10⁻¹⁰ (1.8–5.2 × 10⁻¹⁰) ≈ 1 in 3 billion, coast of south-east South Australia / western Victoria (38.25° S, 140.75° E) |
| Expected number of people in the picture, everyone outdoors, clear sky | 0.057 (0.031–0.11) |
| Same, with real clouds and a realistic share of people outdoors | 0.0055 (0.0024–0.013) |
| Probability that anybody at all is in the picture (realistic) | ≈ 0.5 % (0.2–1.3 %) |

Selected cities (outdoors, clear sky):

| City | Sun elevation | Voyager elevation | P (68 % range) |
|---|---|---|---|
| Sydney | 44.9° | 34.0° | 2.9 × 10⁻¹⁰ (1.7–4.7 × 10⁻¹⁰) |
| Perth | 15.4° | 47.0° | 2.1 × 10⁻¹⁰ (1.2–3.7 × 10⁻¹⁰) |
| Tokyo | 18.1° | 57.5° | 2.0 × 10⁻¹⁰ (1.1–3.3 × 10⁻¹⁰) |
| Manila | 11.3° | 83.9° | 4.7 × 10⁻¹¹ (2.5–8.6 × 10⁻¹¹) |
| Shanghai | 6.5° | 69.3° | 4.7 × 10⁻¹¹ (2.2 × 10⁻¹¹ – 1.0 × 10⁻¹⁰) |
| Jakarta | 2.6° | 70.2° | 1.0 × 10⁻¹¹ (0.3–3.1 × 10⁻¹¹) |
| Hong Kong | 2.8° | 78.8° | 8 × 10⁻¹² (3 × 10⁻¹² – 2.5 × 10⁻¹¹) |
| Beijing | −0.4° | 61.5° | 0 (before sunrise) |

The "realistic" line assumes that 5–30 % of people were outdoors (06:00–10:00 local time on a Wednesday morning, a
generic assumption, not a measurement) and uses the real GridSat-B1 cloud field of that hour, cell by cell
(population-weighted mean cloud opacity 0.36). Under cloud, incoming sunlight and outgoing reflected light are each
transmitted diffusely with T_c ∈ U(0.2, 0.5).

![Probability map](../figures/probability_map.png)

*Figure 4. Probability that a person standing outdoors under a clear sky is in the Pale Blue Dot, as a function of
location (`figures/probability_map.png`).*

**Definitions.** "Averaged over people" (population mean) is P̄_pop = Σᵢ Nᵢ Pᵢ / Σᵢ Nᵢ over the grid cells i of
the good side, with Nᵢ the 1990 GHS-POP population of cell i and Pᵢ the probability for a person standing outdoors
under a clear sky in that cell: the probability for a randomly chosen inhabitant of the good side, assumed to be
outdoors. "Averaged over area" weights the same Pᵢ by cell area instead of population.

**Sensitivity to the person's albedo** (`analysis/albedo_sensitivity.py`, `results/albedo_sensitivity.json`). The
person's intensity, and therefore λ and P ≈ λ, is exactly proportional to ρ (checked numerically to 1e-10). With ρ
fixed and the other parameters drawn as above (population mean, MC median and 68 % range):

| ρ | P̄_pop | ≈ 1 in | Expected people, all outdoors, clear sky |
|---|---|---|---|
| 0.05 | 9.7 × 10⁻¹² (5.4 × 10⁻¹² – 1.7 × 10⁻¹¹) | 103 billion | 0.010 |
| 0.10 | 1.9 × 10⁻¹¹ (1.1–3.4 × 10⁻¹¹) | 51 billion | 0.020 |
| 0.20 | 3.9 × 10⁻¹¹ (2.2–6.9 × 10⁻¹¹) | 26 billion | 0.041 |
| 0.30 | 5.8 × 10⁻¹¹ (3.3–10 × 10⁻¹¹) | 17 billion | 0.061 |
| 0.50 | 9.7 × 10⁻¹¹ (5.4–17 × 10⁻¹¹) | 10 billion | 0.10 |
| 0.80 | 1.6 × 10⁻¹⁰ (0.9–2.7 × 10⁻¹⁰) | 6 billion | 0.16 |

Within the adopted range 0.1–0.5 the albedo is not the dominant uncertainty: at fixed ρ = 0.3 the 68 % range is still
3.3–10 × 10⁻¹¹ (from aerosols, body size and throughput). Earth's own albedo does not enter λ (see above).

### 8.4 Interpretation

The population average (1 in 18 billion) is three times lower than the area average (1 in 6 billion) because most
people on the good side lived near the sunrise line in eastern China, Java and the Philippines, where sunlight
reached them, and their reflected light left, through a long path in the atmosphere. Places with the Sun and Voyager
both reasonably high (south-eastern Australia, Japan) did best. Directly under Voyager the probability is lower again,
because a standing person seen from above shows only head and shoulders: Manila, with Voyager 84° high (and the Sun
only 11° high), is about six times less likely to be "in the picture" than Sydney.

In everyday terms: if everyone on the good side had been standing outside under a clear sky, the image would contain
about 0.06 people's worth of photons, i.e. roughly a one-in-seventeen chance that one person would be in it. With the
clouds and indoor life of an actual Wednesday morning, the chance that anybody at all was in the Pale Blue Dot is
roughly one in two hundred.

Two caveats limit the meaning of "being in the picture". First, our photon count is an upper bound with respect to
the detector's (unknown) absolute quantum efficiency, so the probabilities are too; neglected skylight and ground
reflections work in the opposite direction (up to ×2 near sunrise), so the numbers are best read as
order-of-magnitude estimates. Second, an individual photon carries no label; P is the
probability in the statistical sense of a Poisson process, not a claim that a particular photon can be traced to a
particular person.

## 9. Uncertainties, limitations and verification

| Source | Effect | Treatment |
|---|---|---|
| Photometric noise | ±25–31 % per frame | Empty-aperture method |
| Absolute calibration | ±20 % | Jupiter check (green +17 %) |
| Identification of Earth | low risk overall; each frame only 3.2–3.9σ | Four independent tests |
| Background model | up to ×2 (green, blue) with a cruder method | Plane fit with empty-aperture correction |
| Vidicon absolute quantum efficiency | unknown factor ≤ 1 | Photon count is an upper bound in this respect |
| Person model (albedo, size, posture) | ×2–3 | Monte Carlo |
| Aerosols | ±30 % at low Sun | Monte Carlo |
| Diffuse skylight, ground reflections | may underestimate by up to ×2 near sunrise | Not modelled |
| Outdoor fraction | ×3–20 | Only in the "realistic" line |
| Clouds | ×1.5–3 | Real field; approximate infrared-to-opacity mapping |
| Camera roll | orientation of the rendering only | Stated |

**Independent verification.** A separate reviewer recomputed every result with their own code and partly different
inputs: a different SPICE trajectory file, NAIF's clock kernel instead of the label times, a JPL Horizons observer
table, their own photometry, a different Rayleigh formula and their own population aggregation. Geometry agreed to
better than 0.001°, photometry within 5 %, registrable photons exactly (4.68 × 10⁵), the good-side population within
0.3 % and the population-mean probability within 6 % (5.1 × 10⁻¹¹ vs 5.4 × 10⁻¹¹). The first review (of v0.1) led to
three corrections, all included here: spectral weighting of the photons by the vidicon sensitivity (which roughly
halved the probabilities), reporting the photometric S/N rather than the search statistic, and a single statistical
basis for all probabilities. The reports are published with the repository.

## 10. Corrections to commonly quoted facts

| Commonly quoted | This analysis | Source of the claim |
|---|---|---|
| Earth appears "as a crescent only 0.12 pixel in size" | Phase angle 82.5°, 56.5 % of the disk lit: slightly gibbous, like the Moon shortly after first quarter. NASA/JPL's own ephemeris service, JPL Horizons, gives the same illuminated fraction (56.49 %, phase 82.54°; query below). The caption gives no basis for "crescent". "0.12 pixel" is about half of Earth's true diameter of 0.231 px; the same caption gives Venus as "0.11 pixel in diameter", also about half its true 0.220 px, so the caption's sizes look like angular radii or a factor-2 slip (our interpretation) | JPL press caption P36089 C (1990), reused in NASA PIA00452 |
| Voyager was "more than 4 billion miles from Earth" | 6.055 billion km = 3.76 billion miles (40.48 AU). NASA's PIA23645 caption gives "approximately 3.8 billion miles", consistent with our value | NASA PIA00452 caption |
| Exposures blue 0.72 s, green 0.48 s, violet 0.72 s | Blue 0.48 s, green 0.72 s, violet 0.72 s (telemetry labels, PDS SIS) | Wikipedia, "Pale Blue Dot" |
| Frame time 1979-10-02T17:36:47Z | 1990-02-14 04:48:33–04:54:57 UTC (spacecraft time); wrong clock partition in the label | PDS4 XML labels of the frames |
| The picture shows Earth at 04:48 UTC on 14 February | That is when the light reached Voyager. It left Earth 5 h 37 min earlier, at 23:12–23:18 UTC on 13 February (morning of 14 February in East Asia) | Common simplification |

The Horizons check can be repeated by anyone with one query (quantity 10 = illuminated fraction, 24 = phase angle):
`https://ssd.jpl.nasa.gov/api/horizons.api?format=text&COMMAND='399'&CENTER='500@-31'&MAKE_EPHEM=YES&EPHEM_TYPE=OBSERVER&TLIST='1990-02-14 04:48:33'&TIME_TYPE=UT&QUANTITIES='10,13,24'&ANG_FORMAT=DEG&CSV_FORMAT=YES`
It returns 56.49 % and 82.537° for Earth, and 42.97 % for Venus (`COMMAND='299'`).

## 11. Conclusions

The Pale Blue Dot shows a half-lit Earth facing Voyager with the western Pacific and Australia, at sunrise over
eastern China, seen 40.48 AU away. Earth is genuinely, if faintly, detected in each of the three raw frames, and its
brightness agrees with what is known about Earth's reflectance. At most about 470,000 of its photons could be
registered. Shared among the people on the sunlit, visible side, this gives each person standing outdoors a chance of
roughly 1 in 18 billion of being "in" the picture, and makes it about 0.5 % likely that anybody at all is. The answer
is uncertain by a factor of about two to three, mostly because of how people and the atmosphere near sunrise are
modelled, but it is robust in its order of magnitude: it is very unlikely, but not impossible, that the most famous
picture of humanity contains a photon reflected by a human.

## Data and code availability

Code, results, figures, checksums of all inputs and the methods document: <https://github.com/grzeskot/pale-blue-selfie>.
Licences of the input data: Voyager images NASA/JPL-Caltech (PDS Imaging Node); SPICE kernels NASA NAIF;
GHS-POP © European Union, CC BY 4.0; GridSat-B1 NOAA; Natural Earth public domain.

## Contributions and AI disclosure

The project was conceived and directed by Grzegorz Kot. The analysis code, this text and the independent technical
reviews were produced with the assistance of AI (Anthropic Claude), working as separate roles, under the author's direction
and review. Further contributors are listed in the repository's commit history. All inputs are public and all steps are scripted, so every claim can be checked
independently; corrections are welcome as GitHub issues.

## References

* Acton, C. H. (1996). Ancillary data services of NASA's Navigation and Ancillary Information Facility. *Planet. Space
  Sci.* 44, 65–70.
* Bodhaine, B. A., Wood, N. B., Dutton, E. G. & Slusser, J. R. (1999). On Rayleigh optical depth calculations.
  *J. Atmos. Oceanic Technol.* 16, 1854–1861.
* Danielson, G. E., Kupferman, P. N., Johnson, T. V. & Soderblom, L. A. (1981). Radiometric performance of the Voyager
  cameras. *J. Geophys. Res.* 86(A10), 8683–8689.
* Kasten, F. & Young, A. T. (1989). Revised optical air mass tables and approximation formula. *Appl. Opt.* 28,
  4735–4738.
* Knapp, K. R. et al. (2011). Globally gridded satellite observations for climate studies. *Bull. Amer. Meteor. Soc.*
  92(7), 893–907. doi:10.1175/2011BAMS3039.1 (GridSat-B1).
* Mallama, A. & Hilton, J. L. (2018). Computing apparent planetary magnitudes for The Astronomical Almanac.
  *Astronomy and Computing* 25, 10–24; arXiv:1808.01973.
* Mayorga, L. C. et al. (2016). Jupiter's phase variations from Cassini. *AJ* 152, 209.
* Giorgini, J. D. et al. (1996). JPL's on-line solar system data service. *Bull. Am. Astron. Soc.* 28, 1158
  (JPL Horizons; <https://ssd.jpl.nasa.gov/horizons/>, queried 2026-12-12).
* JPL Office of Public Information (1990). Caption P36089 C, Voyager 1 Solar System Family Portrait. Copy at NSSDCA:
  <https://nssdc.gsfc.nasa.gov/photo_gallery/caption/family_portraits.txt> (accessed 2026-12-12).
* NASA/JPL. PIA00452, "Solar System Portrait – Earth as 'Pale Blue Dot'" (1996).
  <https://science.nasa.gov/photojournal/solar-system-portrait-earth-as-pale-blue-dot/> (accessed 2026-12-12).
* NASA/JPL-Caltech. PIA23645, "Pale Blue Dot Revisited" (2020).
  <https://science.nasa.gov/photojournal/pale-blue-dot-revisited> (accessed 2026-12-12).
* Robinson, T. D. (2026). Inferring and interpreting the visual geometric albedo and phase function of Earth.
  *Planet. Sci. J.* 7(1), 12. doi:10.3847/PSJ/ae2ec6; arXiv:2507.22258 (2025).
* Sagan, C. (1994). *Pale Blue Dot: A Vision of the Human Future in Space.* Random House, New York.
* Schiavina, M., Freire, S., Carioli, A. & MacManus, K. (2023). GHS-POP R2023A – GHS population grid multitemporal
  (1975–2030). European Commission, Joint Research Centre.
* Wenkert, D. et al. (2023). Restoring and archiving Voyager 1 cruise images of Uranus and Neptune. PDS4 bundle
  `urn:nasa:pds:wenkert_pdart16_vgr_rav1ciun`, doi:10.17189/t2r8-rk88; Software Interface Specification JPL D-110368.
* Wikipedia contributors. "Pale Blue Dot". <https://en.wikipedia.org/wiki/Pale_Blue_Dot> (accessed 2026-12-12).
* Willmer, C. N. A. (2018). The absolute magnitude of the Sun in several filters. *ApJS* 236, 47.
