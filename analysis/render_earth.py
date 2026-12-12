"""Step 4: what Earth looked like from Voyager 1 (enlarged), and how small it was in the camera.

Rendering = geometry from SPICE (same kernels as geometry.py) + surface map (Natural Earth 1, bundled with
cartopy) + real clouds from GridSat-B1 11-micron brightness temperature (NOAA CDR, 1990-02-13 21 UTC and
1990-02-14 00 UTC, interpolated linearly to the moment the light left Earth). Cloud opacity from IR is an
approximation (cold = cloud); the rendering is an illustration, not a measurement.
Orientation: Earth's north pole up (celestial north, to within 0.2 deg); the camera's roll is not known
because no C-kernel exists for this sequence, so the image is NOT rotated to the frame orientation.
"""
import json, numpy as np, spiceypy as sp, netCDF4 as nc
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
import cartopy, cartopy.io.shapereader as shpr
from PIL import Image
from common import *

N = 900

def load_kernels():
    for k in ["naif0012.tls", "pck00011.tpc", "earth_620120_260806.bpc", "de440s.bsp", "Voyager_1.a54206u_V0.2_merged.bsp"]:
        sp.furnsh(str(KERNELS / k))

def cloud_field(utc_emit):
    """IR-window brightness temperature interpolated in time; returns lat, lon, Tb grid (K)."""
    fs = [DATA / "gridsat" / "GRIDSAT-B1.1990.02.13.21.v02r01.nc", DATA / "gridsat" / "GRIDSAT-B1.1990.02.14.00.v02r01.nc"]
    t0 = sp.str2et("1990-02-13 21:00 UTC"); t1 = sp.str2et("1990-02-14 00:00 UTC"); te = sp.str2et(utc_emit + " UTC")
    w = (te - t0) / (t1 - t0)
    Tb = []
    for f in fs:
        d = nc.Dataset(f); d.set_auto_maskandscale(False)
        a = d["irwin_cdr"][0].astype(float); bad = a == -31999
        a = a * 0.01 + 200.0; a[bad] = np.nan; Tb.append(a); lat = d["lat"][:]; lon = d["lon"][:]
    T = (1 - w) * Tb[0] + w * Tb[1]
    T = np.where(np.isnan(T), np.where(np.isnan(Tb[0]), Tb[1], Tb[0]), T)
    return lat, lon, T, w

def main():
    load_kernels()
    geo = json.load(open(RESULTS / "geometry.json"))["primary"]
    s = "055590.004"; g = geo[s]
    et = g["et"]
    pe, lt = sp.spkpos("EARTH", et, "J2000", "CN+S", "-31"); et_e = et - lt
    view = -pe / np.linalg.norm(pe)                                       # Earth -> Voyager (J2000)
    sun = sp.spkpos("SUN", et_e, "J2000", "CN+S", "EARTH")[0]; sun /= np.linalg.norm(sun)
    M = sp.pxform("J2000", "ITRF93", et_e)                                # J2000 -> body-fixed
    npole = M.T @ np.array([0, 0, 1.0])
    up = npole - np.dot(npole, view) * view; up /= np.linalg.norm(up)
    right = np.cross(up, view)                                            # image x axis (to the right as seen from Voyager)
    # image plane grid: x to the right, y up, seen from Voyager
    u = np.linspace(-1, 1, N); X, Y = np.meshgrid(u, -u)
    inside = X ** 2 + Y ** 2 < 1
    Z = np.sqrt(np.clip(1 - X ** 2 - Y ** 2, 0, None))
    P = (X[..., None] * right + Y[..., None] * up + Z[..., None] * view)   # unit normals (J2000)
    Pb = P @ M.T                                                          # body-fixed
    lat = np.degrees(np.arcsin(np.clip(Pb[..., 2], -1, 1))); lon = np.degrees(np.arctan2(Pb[..., 1], Pb[..., 0]))
    mu0 = P @ sun; mu = Z
    # surface texture (Natural Earth 1, equirectangular, bundled with cartopy)
    tex = np.asarray(Image.open(cartopy.__path__[0] + "/data/raster/natural_earth/50-natural-earth-1-downsampled.png").convert("RGB")) / 255.0
    th, tw, _ = tex.shape
    ti = np.clip(((90 - lat) / 180 * th).astype(int), 0, th - 1); tj = np.clip(((lon + 180) / 360 * tw).astype(int), 0, tw - 1)
    surf = tex[ti, tj]
    # clouds
    clat, clon, Tb, w = cloud_field(g["earth_emission_utc"].replace("T", " "))
    ci = np.clip(np.round((lat - clat[0]) / (clat[1] - clat[0])).astype(int), 0, len(clat) - 1)
    cj = np.clip(np.round((lon - clon[0]) / (clon[1] - clon[0])).astype(int), 0, len(clon) - 1)
    T = Tb[ci, cj]
    cloud = np.clip((283.0 - T) / 45.0, 0, 1); cloud = np.where(np.isnan(T), 0.0, cloud) ** 0.8
    alb = surf * (1 - cloud[..., None]) + 0.92 * cloud[..., None]
    # shading: Lambert surface + thin Rayleigh-blue limb haze, nightside dark
    lit = np.clip(mu0, 0, None)
    haze = np.array([0.35, 0.55, 1.0]) * (1 - np.exp(-0.25 / np.clip(mu, 0.05, 1)))[..., None] * np.clip(mu0 + 0.1, 0, None)[..., None]
    img = alb * lit[..., None] * 1.15 + 0.6 * haze
    img = np.clip(img, 0, 1) ** (1 / 1.6)
    rgba = np.zeros((N, N, 4)); rgba[..., :3] = img; rgba[..., 3] = inside
    # coastline overlay
    coast = shpr.Reader(shpr.natural_earth("50m", "physical", "coastline"))
    def project(lo, la):
        lo, la = np.radians(lo), np.radians(la)
        v = np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)] @ M          # body -> J2000
        vis = v @ view > 0
        return v @ right, v @ up, vis
    fig = plt.figure(figsize=(16, 8.4), facecolor="black")
    ax = fig.add_axes([0.0, 0.02, 0.52, 0.93]); ax.set_facecolor("black")
    ax.imshow(rgba, extent=(-1, 1, -1, 1), interpolation="bilinear")
    for geom in coast.geometries():
        for line in getattr(geom, "geoms", [geom]):
            xy = np.asarray(line.coords)
            x, y, vis = project(xy[:, 0], xy[:, 1])
            x = np.where(vis, x, np.nan); ax.plot(x, y, color="w", lw=0.35, alpha=0.35)
    # terminator, sub-points, cities
    # sub-spacecraft point as quoted everywhere: Earth-centre line ("intercept"), geodetic latitude (map/GPS)
    sV = (g["subV1_intercept_lon_deg_east"], g["subV1_intercept_geodetic_lat_deg"])
    x, y, _ = project(np.array([sV[0]]), np.array([sV[1]])); ax.plot(x, y, "+", color="cyan", ms=14, mew=2)
    ax.annotate(f"centre of the view\n{sV[1]:.2f}°N {sV[0]:.2f}°E (geodetic)", (x[0], y[0]), (x[0] - 0.95, y[0] - 0.15), color="cyan", arrowprops=dict(arrowstyle="-", color="cyan", lw=0.8), fontsize=10)
    for name, lo, la in [("Manila", 120.98, 14.6), ("Beijing", 116.4, 39.9), ("Shanghai", 121.47, 31.23), ("Tokyo", 139.7, 35.7),
                         ("Jakarta", 106.8, -6.2), ("Sydney", 151.2, -33.9), ("Perth", 115.86, -31.95), ("Ho Chi Minh City", 106.7, 10.8), ("Hong Kong", 114.17, 22.3)]:
        x, y, vis = project(np.array([lo]), np.array([la]))
        if vis[0]:
            ax.plot(x, y, "o", color="yellow", ms=3); ax.text(x[0] + 0.02, y[0] + 0.01, name, color="yellow", fontsize=8)
    ax.set_xlim(-1.05, 1.05); ax.set_ylim(-1.05, 1.05); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"Earth as Voyager 1 saw it (enlarged; clouds from GridSat-B1 IR)\nlight left Earth {g['earth_emission_utc']} UTC; "
                 f"phase {g['phase_angle_deg']:.1f}°, {100*g['illuminated_fraction']:.0f}% of disk lit", color="w", fontsize=12)
    # right panel: true scale in the camera
    ax2 = fig.add_axes([0.56, 0.1, 0.4, 0.75]); ax2.set_facecolor("black")
    d = g["angular_diameter_pixels"]
    for i in range(-2, 3):
        for j in range(-2, 3):
            ax2.add_patch(Rectangle((i - 0.5, j - 0.5), 1, 1, fill=False, ec="0.5", lw=0.8))
    small = Image.fromarray((rgba * 255).astype(np.uint8))
    ax2.imshow(np.asarray(small), extent=(-d / 2, d / 2, -d / 2, d / 2))
    ax2.set_xlim(-2.5, 2.5); ax2.set_ylim(-2.5, 2.5); ax2.set_aspect("equal")
    ax2.set_xticks([]); ax2.set_yticks([])
    ax2.set_title(f"True scale: 5 x 5 pixels of the narrow-angle camera\nEarth's disk = {d:.3f} pixel across "
                  f"({g['angular_diameter_rad']*206264.806:.3f} arcsec)", color="w", fontsize=12)
    plt.savefig(FIGURES / "earth_from_voyager.png", dpi=130, facecolor="black")
    # standalone disk image
    plt.imsave(FIGURES / "earth_from_voyager_disk.png", rgba)
    print("saved; cloud interpolation weight towards 00 UTC =", round(w, 3))

if __name__ == "__main__":
    main()
