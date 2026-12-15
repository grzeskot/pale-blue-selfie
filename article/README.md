# Popular article and press release

Status: **draft v0.1 (2026-12-12), English only.** Polish and Spanish versions will follow once the English text
is approved.

| File | Content |
|---|---|
| `en/article.md` | Popular-science article (~1,800 words) |
| `en/press-release.md` | One-page press release |

All facts come from the reviewed analysis v0.2 (`docs/METHODS.md`, `results/*.json`), approved by the independent
reviewer. No number in the article goes beyond those results.

## Fact check: every claim and its source

| Claim in the article | Value used | Source |
|---|---|---|
| Date of the image, Valentine's Day | 1990-02-14, 04:48–04:55 UTC | METHODS §2 (VICAR labels) |
| Distance | 40.48 AU = 6.055 bn km = 3.76 bn mi | METHODS §0, §3, §10 |
| Light travel time | 5 h 36.6 min ("5 h 37 min") | METHODS §0 |
| Angular size | 0.434″ = 0.231 px ("about a quarter of a pixel") | METHODS §0 |
| Phase angle, lit fraction | 82.54°, 56.5 % | METHODS §0, §3, §10 |
| Lit regions, terminator through eastern China, Beijing Sun −0.4°, Shanghai +6.5° | | METHODS §7 |
| Centre point | 11.31° N, 116.09° E geodetic; drifts to 114.49° E (1.6°) | METHODS §0, §3 |
| Local solar time at centre | 06:42 | METHODS §0 |
| Light left Earth 13 Feb 23:12 UTC = 14 Feb morning in East Asia | | METHODS §0, §7 |
| SPICE vs Horizons agree < 0.001° | 0.0008° | METHODS §3 |
| Earth signal 3–4× noise; four identification tests | S/N 3.9 / 3.2 / 3.4 | METHODS §4 |
| Calibration (Danielson 1981), Jupiter check 20 min earlier | | METHODS §5 |
| ≤ 470,000 registrable photons (upper limit) | 4.7 × 10⁵ | METHODS §6; review-v0.2 point 1 (wording "at most") |
| Person model, 400 Monte Carlo runs | | METHODS §8 |
| 1 in 18 bn (1 in 9–34 bn), order-of-magnitude estimate (QE lowers it, skylight up to ×2 raises it) | 5.4 × 10⁻¹¹ (2.9 × 10⁻¹¹ – 1.1 × 10⁻¹⁰) | METHODS §6, §8, §9; technical review note |
| Powerball 1 in 292 million → ~60× | 1 in 292,201,338 (current game matrix 5/69 + 1/26) | Lottery odds, standard combinatorics |
| 6/49 lottery 1 in 14 million → >1,000× | C(49,6) = 13,983,816 | Combinatorics |
| City odds | Sydney 2.9e-10, Perth 2.1e-10, Tokyo 2.0e-10, Manila 4.7e-11, Shanghai 4.7e-11, Jakarta 1.0e-11, Hong Kong 8e-12; best inhabited 3.3e-10 | METHODS §8 (MC medians) |
| Sydney "about 10 a.m." | 23:12 UTC + 11 h (AEDT, summer time in Feb 1990) | Time-zone arithmetic **[editor's inference]** |
| Manila low despite Voyager overhead | | METHODS §8 |
| 1.05 bn people on the good side, 5.32 bn total ("a fifth") | | METHODS §8 |
| 0.06 people if all outdoors/clear → ≈ 1 in 18 chance | 0.057; 1 − e^−0.057 = 0.055 | METHODS §8 |
| ≈ 0.005 realistic → ≈ 1 in 200 | 0.0055 (0.0024–0.013) | METHODS §8 |
| Wednesday morning | | METHODS §7 |
| "Were you in it?" box: Earth emission times 23:11:55 / 23:15:07 / 23:18:19 UTC, light time 5 h 36 min 38 s | 5.61062 h | `results/geometry.json` (`earth_emission_utc`, `light_time_h`) |
| Night-side table: zero for the hemisphere not facing Voyager; night side facing Voyager incl. Kraków (Voyager 4.8° up, Sun −53°), Moscow 15.8°, Cairo 10.0°, Nairobi 10.2°, Mumbai 47.6°; not facing: Cape Town −12.6°, Seattle −11.6° | | **[editor's computation]**, spherical Earth, sub-spacecraft point from `geometry.json` |
| Moon 4 days past full, ~80 % lit | Full moon = total lunar eclipse 1990-02-09 ~19:11 UTC (en.wikipedia.org/wiki/February_1990_lunar_eclipse); 4.2 d later phase angle ≈ 51°, lit (1 + cos 51°)/2 ≈ 81 % | **[editor's computation]** |
| Illuminance: sun ~1e5 lx, moonlight 0.1–0.2 lx, street lamp 10–50 lx, starlight ~1e-4 lx; odds = 5.4e-11 × ratio | | Typical textbook values; **rough estimate, not part of the analysis** (user approved as approximation 2026-12-14) |
| Local times in the box | UTC offsets valid in Feb 1990: JST/KST +9, CST/PHT/HKT/AWST/SGT/MYT +8, ICT/WIB +7, AEDT +11, NZDT +13, HST −10 | Time-zone arithmetic **[editor's inference]** |
| "On the good side?" per place | Sun / Voyager elevation computed by the editor with a spherical Earth from the sub-solar and sub-spacecraft points in `geometry.json` (e.g. Tokyo 18.1°/57.6°, Beijing −0.3°, Hong Kong 2.8°, Bangkok −7.9°, Singapore −2.0°, Auckland 59.9°/16.9°, Honolulu 54.9°/7.7°, Seattle 18.6°/−11.6°); matches METHODS §8 values within 0.4° | **[editor's computation]**, quick check, not part of the pipeline |
| Corrections (crescent, 4 bn miles, exposure swap, wrong 1979 label date) | | METHODS §2, §10 |
| Horizons Illu% 56.49 %; "0.12 px" ≈ half diameter (Venus 0.11 vs 0.22 px); 1990 caption P36089 C source of "crescent" and ">4 bn mi"; PIA23645 ≈ 3.8 bn mi; Voyager 40.361 AU from Sun, 32.8° above ecliptic | | project file review-crescent/CRESCENT_CHECK.md |
| Uncertainties ±30 % stat, ±20 % syst, ×2–3 person model | | METHODS §9 |
| Independent review agreement within 6 % | | review-v0.2 |
| Sagan quote "That's here. That's home. That's us." | | Sagan, *Pale Blue Dot* (1994) |
| Sagan pushed for the image; cameras switched off soon after; 60-frame Family Portrait; 2020 remaster PIA23645 | | NASA/JPL pages linked in the article |

## Open points for the author

* Author: Grzegorz Kot (confirmed). Sole author, with AI assistance; no other contributors. Still open: author's role and quote, contact email/phone, credit line: placeholders `[...]`.
* `figures/earth_from_voyager.png` on `main` still labels the centre "11.23° N" (geocentric); the fix to 11.31° N is on branch `fix/render-geodetic-label`.
* Links in "Find out more" were found by web search on 2026-12-12 and should be clicked once before publication.
