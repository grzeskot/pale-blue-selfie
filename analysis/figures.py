"""Step 6: summary figures (probability map, photometry vs. independent prior)."""
import json, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import cartopy.crs as ccrs, cartopy.feature as cf
from common import *

def main():
    geo = json.load(open(RESULTS / "geometry.json"))["primary"]["055590.004"]
    P = np.load(RESULTS / "probability_map.npy")
    res = json.load(open(RESULTS / "probability.json")); RES = res["grid_deg"]
    lat = np.arange(-90 + RES / 2, 90, RES); lon = np.arange(-180 + RES / 2, 180, RES)
    proj = ccrs.NearsidePerspective(central_longitude=geo["subV1_nearpoint_lon_deg_east"],
                                    central_latitude=geo["subV1_nearpoint_geodetic_lat_deg"], satellite_height=3.6e8)
    fig = plt.figure(figsize=(9, 9)); ax = plt.axes(projection=proj); ax.set_global()
    ax.add_feature(cf.LAND, color="0.85"); ax.add_feature(cf.OCEAN, color="0.95"); ax.coastlines(lw=0.5)
    with np.errstate(divide="ignore"):
        m = ax.pcolormesh(lon, lat, np.log10(P), transform=ccrs.PlateCarree(), cmap="viridis", vmin=-12, vmax=-9, alpha=0.85)
    plt.colorbar(m, ax=ax, shrink=0.7, label="log10 P(person in the picture)")
    ax.set_title("Probability that a photon reflected by one person\ncould be registered in the three Pale Blue Dot frames\n(outdoors, clear sky; Monte Carlo median)")
    plt.savefig(FIGURES / "probability_map.png", dpi=120, bbox_inches="tight")
    ph = json.load(open(RESULTS / "photometry.json"))["earth"]
    fig, ax = plt.subplots(figsize=(6, 4))
    for i, (s, d) in enumerate(ph.items()):
        ax.errorbar(d["effective_wavelength_nm"], d["pPhi"], yerr=d["pPhi_sigma"], fmt="o", color="k", label="Voyager 1, this work" if i == 0 else None)
        ax.plot(d["effective_wavelength_nm"], d["pPhi_prior_Robinson2025"], "s", mfc="none", color="tab:blue", ms=9,
                label="independent prior (Robinson 2025)" if i == 0 else None)
        ax.annotate(d["filter"].lower(), (d["effective_wavelength_nm"], d["pPhi"]), (6, 6), textcoords="offset points")
    ax.set_xlabel("effective wavelength (nm)"); ax.set_ylabel("disk-integrated reflectance  p·Φ(82.5°)")
    ax.set_ylim(0, 0.16); ax.legend(); ax.set_title("Brightness of the Pale Blue Dot")
    plt.tight_layout(); plt.savefig(FIGURES / "photometry_vs_prior.png", dpi=120)

if __name__ == "__main__":
    main()
