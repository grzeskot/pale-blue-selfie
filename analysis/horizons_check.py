"""Step 1b: independent cross-check of geometry with JPL Horizons (trajectory VOYAGER_1_ST+REFIT2022).

Horizons ObsSub-LAT/LON for Earth is the geodetic latitude of the point where the line
Earth-centre -> observer pierces the ellipsoid (= our 'intercept' convention).
The raw Horizons answer is stored in results/horizons_raw_*.txt.
"""
import json
import time, re, urllib.parse, urllib.request
from common import *

API = "https://ssd.jpl.nasa.gov/api/horizons.api"

def query(t):
    p = dict(format="text", COMMAND="'399'", CENTER="'500@-31'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'OBSERVER'",
             TLIST=f"'{t}'", TIME_TYPE="'UT'", QUANTITIES="'1,10,13,14,15,19,20,24'", ANG_FORMAT="'DEG'",
             EXTRA_PREC="'YES'", CSV_FORMAT="'YES'")
    url = API + "?" + urllib.parse.urlencode(p)
    for attempt in range(5):  # the API occasionally resets connections; retry with backoff
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read().decode()
        except OSError:
            if attempt == 4:
                raise
            time.sleep(2 ** (attempt + 1))

def main():
    geo = json.load(open(RESULTS / "geometry.json"))["primary"]
    out = {}
    for s, g in geo.items():
        t = g["scet_utc"].replace("T", " ").rstrip("Z")[:23]
        txt = query(t)
        (RESULTS / f"horizons_raw_{s}.txt").write_text(txt)
        hdr = [h.strip() for h in re.search(r"\n\s*(Date__\(UT\).*)\n", txt).group(1).split(",")]
        row = [v.strip() for v in re.search(r"\$\$SOE\n(.*)\n\$\$EOE", txt).group(1).split(",")]
        d = dict(zip(hdr, row))
        h = dict(distance_au=float(d["delta"]), phase_deg=float(d["S-T-O"]), illum_pct=float(d["Illu%"]),
                 subV1_lon_east=float(d["ObsSub-LON"]), subV1_lat=float(d["ObsSub-LAT"]),
                 subsolar_lon_east=float(d["SunSub-LON"]), subsolar_lat=float(d["SunSub-LAT"]),
                 ang_diam_arcsec=float(d["Ang-diam"]), ra=float(d["R.A._____(ICRF)_____"]) if "R.A._____(ICRF)_____" in d else None)
        cmp = dict(
            d_distance_km=(g["distance_au"] - h["distance_au"]) * AU_KM,
            d_phase_deg=g["phase_angle_deg"] - h["phase_deg"],
            d_subV1_lon_deg=((g["subV1_intercept_lon_deg_east"] - h["subV1_lon_east"] + 180) % 360) - 180,
            d_subV1_lat_deg=g["subV1_intercept_geodetic_lat_deg"] - h["subV1_lat"],
            d_subsolar_lon_deg=((g["subsolar_lon_deg_east"] - h["subsolar_lon_east"] + 180) % 360) - 180)
        out[s] = dict(horizons=h, spice_minus_horizons=cmp)
        print(s, {k: round(v, 5) for k, v in cmp.items()})
    save_json(out, "horizons_check.json")

if __name__ == "__main__":
    main()
