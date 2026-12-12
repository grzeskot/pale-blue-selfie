"""Step 0: download all primary data (SPICE kernels from NAIF, raw Voyager frames from PDS).

Files are verified against data/checksums.sha256 when that file exists; otherwise it is created.
Run:  python analysis/fetch_data.py
"""
import sys, time, urllib.request
from common import *

NAIF = "https://naif.jpl.nasa.gov/pub/naif/"
KERNEL_URLS = [
    NAIF + "generic_kernels/lsk/naif0012.tls",
    NAIF + "generic_kernels/pck/pck00011.tpc",
    NAIF + "generic_kernels/pck/earth_620120_260806.bpc",
    NAIF + "generic_kernels/spk/planets/de440s.bsp",
    NAIF + "VOYAGER/kernels/spk/Voyager_1.a54206u_V0.2_merged.bsp",
    NAIF + "VOYAGER/kernels/spk/vgr1.x2100.bsp",
    NAIF + "VOYAGER/kernels/ik/vg1_issna_v02.ti",
]

def get(url, dest):
    if dest.exists():
        return
    print("downloading", url)
    req = urllib.request.Request(url, headers={"User-Agent": "pale-blue-selfie-analysis"})
    for attempt in range(5):
        try:
            tmp = dest.with_suffix(dest.suffix + ".part")
            with urllib.request.urlopen(req, timeout=300) as r, open(tmp, "wb") as f:
                while chunk := r.read(1 << 20):
                    f.write(chunk)
            break
        except OSError as e:
            print("  retry", attempt + 1, e); time.sleep(5 * (attempt + 1))
    else:
        sys.exit(f"failed to download {url}")
    tmp.rename(dest)

GRIDSAT = ["https://noaa-cdr-gridsat-b1-pds.s3.amazonaws.com/data/1990/GRIDSAT-B1.1990.02.13.21.v02r01.nc",
           "https://noaa-cdr-gridsat-b1-pds.s3.amazonaws.com/data/1990/GRIDSAT-B1.1990.02.14.00.v02r01.nc"]
GHSL = ("https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_POP_GLOBE_R2023A/"
        "GHS_POP_E1990_GLOBE_R2023A_4326_30ss/V1-0/GHS_POP_E1990_GLOBE_R2023A_4326_30ss_V1_0.zip")
JUPITER = ["055580.024", "055590.001", "055590.002"]   # Jupiter frames used as a calibration check

def main():
    (DATA / "gridsat").mkdir(exist_ok=True); (DATA / "ghsl").mkdir(exist_ok=True)
    for u in GRIDSAT:
        get(u, DATA / "gridsat" / u.rsplit("/", 1)[1])
    get(GHSL, DATA / "ghsl" / GHSL.rsplit("/", 1)[1])
    for u in KERNEL_URLS:
        get(u, KERNELS / u.rsplit("/", 1)[1])
    for s in ALL_FRAMES + JUPITER:
        for ext in ("vic", "xml"):
            name = f"VGR_1223-MAMQTV-{s[:6]}-DATA-{s}.{ext}"
            get(QEDR_BASE + name, FRAMES / name)
    files = sorted(list(KERNELS.glob("*")) + list(FRAMES.glob("*")) + list((DATA / "gridsat").glob("*.nc"))
                   + list((DATA / "ghsl").glob("*.zip")))
    sums = {str(p.relative_to(ROOT)): sha256(p) for p in files}
    ck = ROOT / "data" / "checksums.sha256"
    if ck.exists():
        ref = dict(reversed(l.split("  ", 1)) for l in ck.read_text().split("\n") if l.strip())
        bad = [k for k, v in sums.items() if k in ref and ref[k] != v]
        missing = [k for k in ref if k not in sums]
        if bad or missing:
            sys.exit(f"CHECKSUM MISMATCH: {bad} missing: {missing}")
        print("all checksums OK")
    else:
        ck.write_text("".join(f"{v}  {k}\n" for k, v in sums.items()))
        print("wrote", ck)

if __name__ == "__main__":
    main()
