"""Step 2: find Earth in each raw narrow-angle frame.

Earth is expected to be a faint unresolved source (0.23 px disk) spread by the camera PSF over a few
pixels. The scan platform drifted between exposures, so Earth is searched for independently in each frame.
Algorithm (no prior knowledge of Earth's position is used):
  1. residual = image - 9x9 running median (removes bias, dark current, scattered-light rays, gradients)
  2. mask detector blemishes: pixels with residual > 4 DN in any of three Venus frames taken minutes later
  3. reject telemetry bit errors: bright runs confined to a single image line (see spike_mask)
  4. statistic = residual summed in a 3x3 box; candidate must have >= 3 pixels with residual >= 2 DN
  5. rank candidates by statistic / (robust sigma of the 3x3-sum map)
The top candidate of each frame is then checked against three independent tests (see METHODS.md).
"""
import numpy as np
from scipy import ndimage as nd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from common import *

EDGE = dict(top=45, bottom=20, left=20, right=20)

def residual(img):
    im = img.astype(float)
    r = im - nd.median_filter(im, size=9)
    r[:EDGE["top"]] = 0; r[-EDGE["bottom"]:] = 0; r[:, :EDGE["left"]] = 0; r[:, -EDGE["right"]:] = 0
    return r

def spike_mask(r):
    """Telemetry bit errors appear as bright runs confined to ONE image line (a real point source
    spreads over several lines through the optics/vidicon PSF). Flag pixels > 15 DN whose brightest
    neighbour in the lines above/below is < 20 % of their value, and extend the flag 3 px along the line."""
    up = nd.maximum_filter(np.roll(r, 1, axis=0), size=(1, 3))
    dn = nd.maximum_filter(np.roll(r, -1, axis=0), size=(1, 3))
    m = (r > 15) & (np.maximum(up, dn) < 0.2 * r)
    return nd.binary_dilation(m, structure=np.ones((1, 7), bool))

def candidates(r, mask, n=10):
    rr = np.where(mask, 0, r)
    s3 = nd.uniform_filter(rr, 3) * 9
    npos = nd.uniform_filter((rr >= 2).astype(float), 3) * 9
    sig = 1.4826 * np.median(np.abs(s3[100:700, 100:700] - np.median(s3[100:700, 100:700])))
    score = np.where(npos >= 2.5, s3 / sig, 0)
    out = []
    for k in np.argsort(score.ravel())[::-1]:
        y, x = divmod(int(k), r.shape[1])
        if score[y, x] <= 0: break
        if any(abs(y - a) < 5 and abs(x - b) < 5 for a, b, *_ in out): continue
        out.append((y, x, float(score[y, x]), float(s3[y, x])))
        if len(out) == n: break
    return out, sig

def main():
    R = {s: residual(read_vicar(frame_path(s))[0]) for s in ALL_FRAMES}
    blem = np.zeros((800, 800), bool)
    for s in REFERENCE_FRAMES:
        blem |= R[s] > 4
    blem = nd.binary_dilation(blem, iterations=1)
    result = {}
    for s in EARTH_FRAMES:
        sp = spike_mask(R[s])
        cands, sig = candidates(R[s], blem | sp)
        result[s] = dict(sigma_3x3=sig, n_blemish_px=int(blem.sum()), n_spikes=int(sp.sum()),
                         candidates=[dict(line=y, sample=x, snr=sn, sum3x3_dn=sm) for y, x, sn, sm in cands])
        print(s, EARTH_FRAMES[s]["filter"], "sigma(3x3 sum)=%.2f DN" % sig)
        for c in result[s]["candidates"][:5]:
            print("    line %(line)4d sample %(sample)4d  S/N %(snr)5.1f  sum3x3 %(sum3x3_dn)5.1f DN" % c)
        top = result[s]["candidates"][0]
        # is the same detector position bright in the other frames? (would indicate a detector artefact)
        y, x = top["line"], top["sample"]
        result[s]["same_pixel_in_other_frames_dn"] = {o: float(R[o][y-1:y+2, x-1:x+2].sum()) for o in ALL_FRAMES if o != s}
    save_json(result, "earth_detection.json")
    # figure: full frames + cut-outs
    fig, ax = plt.subplots(2, 3, figsize=(15, 10))
    for i, s in enumerate(EARTH_FRAMES):
        img, _ = read_vicar(frame_path(s)); c = result[s]["candidates"][0]
        ax[0, i].imshow(img, cmap="gray", vmin=np.percentile(img, 1), vmax=np.percentile(img, 99.5))
        ax[0, i].add_patch(plt.Circle((c["sample"], c["line"]), 18, fill=False, color="cyan", lw=1.5))
        ax[0, i].set_title(f"{s}  {EARTH_FRAMES[s]['filter']}  {EARTH_FRAMES[s]['exp_s']} s (raw DN)")
        y, x = c["line"], c["sample"]
        cut = img[y-12:y+13, x-12:x+13].astype(float)
        im = ax[1, i].imshow(cut - np.median(cut), cmap="magma", vmin=-2, vmax=12, extent=(x-12.5, x+12.5, y+12.5, y-12.5))
        ax[1, i].set_title(f"Earth: line {y}, sample {x}  (S/N {c['snr']:.1f})")
        plt.colorbar(im, ax=ax[1, i], fraction=0.046, label="DN above local background")
    plt.tight_layout(); plt.savefig(FIGURES / "earth_detection.png", dpi=110)

if __name__ == "__main__":
    main()
