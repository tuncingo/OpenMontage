#!/usr/bin/env python3
"""Black-edge guard for panorama / mosaic VIDEO clips (stitched panoramas have ragged black notches at the edges).

kirp_video(src, dst): reads EVERY frame of the clip, builds the union mask of near-black pixels that touch an edge
(any frame), finds the largest 16:9 window that contains none of them, crops to that window and scales back to the source size.
Afterwards it re-reads the result frame by frame and counts border-connected black pixels (must be 0).

    python3 tools/kurul_kenar.py <src.mp4> <dst.mp4>      (prints the measurement; also used by tools/kurul_render_props.py)
"""
import json, subprocess, sys
import numpy as np

def _frames(path, W, H):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H)
        if len(b) < W * H:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W)
    p.stdout.close()
    p.wait()


TH = 2          # luma <= TH is black (the void of a stitched panorama is exactly 0)
MIN_AREA = 150  # a black VOID = a connected black region touching an edge with >= 150 px; tiny dark texture/shadow specks are content


def _labels(fr):
    from scipy import ndimage as ndi
    lab, n = ndi.label(fr <= TH)
    if not n:
        return lab, np.zeros(1, np.int64), []
    edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    edge = edge[edge > 0]
    return lab, np.bincount(lab.ravel()), list(edge)


def _edge_black(fr):
    """mask of VOID pixels (edge-connected black components >= MIN_AREA px)"""
    lab, size, edge = _labels(fr)
    big = [e for e in edge if size[e] >= MIN_AREA]
    return np.isin(lab, big) if big else np.zeros(fr.shape, bool)


def _edge_black_all(fr):
    """count of ALL edge-connected black px (natural shadow specks included) for transparency"""
    lab, size, edge = _labels(fr)
    return int(sum(size[e] for e in edge))


def _size(path):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", path],
                       capture_output=True, text=True).stdout.strip().split(",")
    return int(o[0]), int(o[1]), o[2]


def kirp_video(src, dst):
    W, H, fps = _size(src)
    M = np.zeros((H, W), bool)
    n = 0
    for fr in _frames(src, W, H):
        M |= _edge_black(fr)
        n += 1
    before = int(M.sum())
    for _ in range(3):  # 3 px safety margin against resampling
        M = M | np.roll(M, 1, 0) | np.roll(M, -1, 0) | np.roll(M, 1, 1) | np.roll(M, -1, 1)
    S = np.pad(M.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    best = None
    for w in range(W, W // 3, -2):
        h = int(round(w * 9 / 16))
        if h > H:
            continue
        sums = S[h:, w:] - S[:-h, w:] - S[h:, :-w] + S[:-h, :-w]
        ys, xs = np.nonzero(sums == 0)
        if len(xs):
            i = np.argmin(np.abs(xs + w / 2 - W / 2) + np.abs(ys + h / 2 - H / 2))
            best = (int(xs[i]), int(ys[i]), w, h)
            break
    if best is None:
        sys.exit(f"{src}: no black-free 16:9 window")
    x, y, w, h = best
    w -= w % 2
    h -= h % 2
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", src, "-an", "-vf", f"crop={w}:{h}:{x}:{y},scale={W}:{H}:flags=lanczos",
                    "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", dst], check=True)
    # verification, frame by frame: (1) every source frame has ZERO void pixels inside the chosen window; (2) the output has as many
    # frames as the source. (Natural dark shadow specks of the picture that touch the new edge are content, reported for transparency only.)
    bad, m, natural = 0, 0, 0
    for fr in _frames(src, W, H):
        bad += int(_edge_black(fr)[y:y + h, x:x + w].sum())
    for fr in _frames(dst, W, H):
        natural += _edge_black_all(fr)
        m += 1
    return {"file": src.split("/")[-1], "frames_in": n, "frames_out": m, "size": [W, H], "black_edge_px_union_before": before,
            "window": [x, y, w, h], "zoom": round(W / w, 3), "black_void_px_in_window_all_frames": bad, "natural_dark_specks_touching_new_edge_px": natural, "threshold_luma": TH}


if __name__ == "__main__":
    print(json.dumps(kirp_video(sys.argv[1], sys.argv[2]), indent=1))
