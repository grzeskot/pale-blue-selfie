"""Shared constants, paths and helpers for the Pale Blue Selfie analysis.

Every number used here is cited in docs/METHODS.md.
"""
import hashlib, json, os, re
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "external"          # downloaded primary data (not committed, see fetch_data.py)
KERNELS = DATA / "spice"
FRAMES = DATA / "pds_qedr"
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"
for d in (DATA, KERNELS, FRAMES, RESULTS, FIGURES):
    d.mkdir(parents=True, exist_ok=True)

AU_KM = 149597870.7
H = 6.62607015e-34       # J s
C = 299792458.0          # m/s

# ---- Pale Blue Dot narrow-angle frames (Voyager 1, VGR_1223 tape MAMQTV 055590) ----
# FDS counts, filters, exposures from the VICAR labels (see SIS Appendix E, JPL D-110368).
QEDR_BASE = ("https://planetarydata.jpl.nasa.gov/w10n/reviews/c99735f782e66f80411439e71075b67f/"
             "wenkert_pdart16_vgr_rav1ciun/data/qedr/vgr1/")
EARTH_FRAMES = {           # key: file suffix
    "055590.004": dict(filter="VIOLET", exp_s=0.720),
    "055590.006": dict(filter="GREEN",  exp_s=0.720),
    "055590.007": dict(filter="BLUE",   exp_s=0.480),
}
# Frames of other targets taken minutes later with the same camera: used ONLY to flag detector blemishes
REFERENCE_FRAMES = ["055590.008", "055590.009", "055590.010"]   # Venus, blue/violet/green
ALL_FRAMES = list(EARTH_FRAMES) + REFERENCE_FRAMES

def frame_path(suffix):
    return FRAMES / f"VGR_1223-MAMQTV-{suffix[:6]}-DATA-{suffix}.vic"

# ---- Voyager 1 narrow-angle camera (Danielson et al. 1981, JGR 86, 8683, Table 1 & 2) ----
NA_FOCAL_MM = 1502.38
NA_TNUMBER = 12.11
NA_FNUMBER_NOMINAL = 8.5          # nominal f/8.5 (Smith et al. 1977); used only for aperture area
NA_PIXEL_RAD = 9.12e-6            # angle subtended by one pixel (Table 1)
OMEGA0_5p2AU = {"VIOLET": 515.63, "BLUE": 628.75, "GREEN": 304.99}   # DN/s for I/F=1 at 5.2 AU (Table 2, VGR1 NA)
OMEGA0_REF_AU = 5.20

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def read_vicar(path):
    """Minimal reader for the single-band BYTE VICAR files of the RAV1CIUN QEDR collection."""
    raw = open(path, "rb").read()
    lblsize = int(re.search(rb"LBLSIZE=\s*(\d+)", raw).group(1))
    hdr = raw[:lblsize].decode("latin1")
    nl = int(re.search(r"\bNL=(\d+)", hdr).group(1)); ns = int(re.search(r"\bNS=(\d+)", hdr).group(1))
    assert re.search(r"FORMAT='BYTE'", hdr) and re.search(r"\bNB=1\b", hdr)
    img = np.frombuffer(raw[lblsize:lblsize + nl * ns], dtype=np.uint8).reshape(nl, ns)
    labels = {k: v.strip("'").strip() for k, v in re.findall(r"(\w+)=('(?:[^']*)'|[^ ]+)", hdr)}
    return img, labels

def save_json(obj, name):
    p = RESULTS / name
    with open(p, "w") as f:
        json.dump(obj, f, indent=2, default=float)
    return p
