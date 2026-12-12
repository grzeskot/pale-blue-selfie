"""Figure 1 of the RNAAS note: probability map (from results/probability_map.npy) as a journal-ready PDF.

Same data and projection as analysis/figures.py; title moved to the caption, key places marked.
Run from the repository root: python rnaas/make_figure.py
"""
import json
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import cartopy.crs as ccrs, cartopy.feature as cf

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"

geo = json.load(open(RESULTS / "geometry.json"))["primary"]["055590.004"]
P = np.load(RESULTS / "probability_map.npy")
RES = json.load(open(RESULTS / "probability.json"))["grid_deg"]
lat = np.arange(-90 + RES / 2, 90, RES); lon = np.arange(-180 + RES / 2, 180, RES)
clon, clat = geo["subV1_intercept_lon_deg_east"], geo["subV1_intercept_geodetic_lat_deg"]  # 11.31 N geodetic, as in the text
proj = ccrs.NearsidePerspective(central_longitude=clon, central_latitude=clat, satellite_height=3.6e8)

plt.rcParams.update({"font.size": 9})
fig = plt.figure(figsize=(4.6, 4.0)); ax = plt.axes(projection=proj); ax.set_global()
ax.add_feature(cf.LAND, color="0.85"); ax.add_feature(cf.OCEAN, color="0.95"); ax.coastlines(lw=0.4)
with np.errstate(divide="ignore"):
    m = ax.pcolormesh(lon, lat, np.log10(P), transform=ccrs.PlateCarree(), cmap="viridis",
                      vmin=-12, vmax=-9, alpha=0.85, rasterized=True)
cb = plt.colorbar(m, ax=ax, shrink=0.8, pad=0.03)
cb.set_label(r"$\log_{10} P$ (person in the picture)")
ax.plot(clon, clat, marker="+", color="k", ms=9, mew=1.2, transform=ccrs.PlateCarree())
for name, la, lo in [("Sydney", -33.87, 151.21), ("Tokyo", 35.68, 139.69),
                     ("Manila", 14.60, 120.98), ("Shanghai", 31.23, 121.47)]:
    ax.plot(lo, la, "o", ms=2.5, color="w", mec="k", mew=0.5, transform=ccrs.PlateCarree())
    left = name == "Shanghai"
    ax.text(lo + (-1.5 if left else 1.5), la + 1.0, name, fontsize=7, ha="right" if left else "left",
            transform=ccrs.PlateCarree())
out = Path(__file__).resolve().parent / "figure1.pdf"
plt.savefig(out, bbox_inches="tight", dpi=300)
print(out)
