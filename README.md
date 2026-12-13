# Pale Blue Selfie

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25149986.svg)](https://doi.org/10.5281/zenodo.25149986)

Were *you* in the Pale Blue Dot? An open, reproducible re-analysis of Voyager 1's famous 14 February 1990
image of Earth, starting from the raw frames in NASA's Planetary Data System and NASA/JPL's SPICE geometry.

This repository answers four questions:

1. **What would Earth have looked like** in the Pale Blue Dot if it were enlarged? → `figures/earth_from_voyager.png`
2. **Which point on Earth is at the centre** of the view? → 11.31° N, 116.09° E (geodetic, as on a map; South China Sea, west of Palawan), 06:42 local solar time
3. **How much light from Earth** is in the picture? → at most about 470,000 photons the camera could register in the three colour frames (an upper bound, weighted by the vidicon's spectral sensitivity; 770,000 passed the optics)
4. **What is the chance that a given person** on the sunlit side facing Voyager is "in the picture" (reflected a photon the camera could register)? → of the order of 1 in 18 billion per person outdoors under a clear sky (68 %: 1 in 9 to 34 billion); about 0.06 people expected if everyone had been outdoors under a clear sky, and about a 0.5 % chance that anyone was in it with realistic clouds and time spent outdoors. These are order-of-magnitude estimates: the unknown absolute detector efficiency (≤ 1) would lower them, the neglected diffuse skylight could raise them by up to ×2.

Full method, sources and uncertainties: [`docs/METHODS.md`](docs/METHODS.md).

## Layout

| Path | Content |
|---|---|
| `analysis/` | Python pipeline (`run_all.py` runs every step) |
| `data/checksums.sha256` | SHA-256 of every downloaded input file |
| `data/external/` | downloaded primary data (not committed; created by `fetch_data.py`) |
| `results/` | all numerical results (JSON) and raw JPL Horizons answers |
| `figures/` | figures |
| `docs/METHODS.md` | methods, assumptions, references |
| `paper/` | technical write-up |
| `rnaas/` | short research note (draft for Research Notes of the AAS) |

## Reproduce

```
pip install -r requirements.txt     # exact versions used: requirements-lock.txt
python analysis/run_all.py
```

## Credits and licences of the data

Voyager images: NASA/JPL-Caltech, PDS Imaging Node (PDART bundle by D. Wenkert et al.). SPICE kernels: NASA NAIF.
Population: GHS-POP R2023A © European Union, CC BY 4.0. Clouds: NOAA CDR GridSat-B1. Maps: Natural Earth.

## How to cite

Grzegorz Kot and the Pale Blue Selfie contributors (2026), *Pale Blue Selfie: an open re-analysis of Voyager 1's
Pale Blue Dot image*, version 1.0.0, Zenodo, doi:[10.5281/zenodo.25149986](https://doi.org/10.5281/zenodo.25149986) (all versions; version 1.0.0 is
doi:[10.5281/zenodo.25149987](https://doi.org/10.5281/zenodo.25149987)). See also `CITATION.cff`.

## Licence

All material in this repository (code, text, figures and numerical results) is licensed under CC BY 4.0, see
[`LICENSE`](LICENSE). Input data keep their own licences (above).
