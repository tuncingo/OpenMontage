#!/usr/bin/env python3
"""3B deneme sahnesi geometrisi: NASA Bennu şekil modeli (STL) + küçük yüzey ayrıntısı (bizim, temsili) + kayalar.
Kullanım: python3 tools/3d/geometri.py <bennu.stl> <cikti_klasoru>
Çıktı: mesh.bin (float32: köşe sayısı x [x,y,z, nx,ny,nz, renk]), sahne.json (kamera yolu, güneş yönü). Sabit tohum: aynı girdi aynı sahne.
Model: https://science.nasa.gov/3d-resources/asteroid-101955-bennu/ (NASA, OSIRIS-REx)."""
import json
import math
import sys

import numpy as np

rng = np.random.default_rng(7)


def stl_oku(yol):
    d = np.fromfile(yol, dtype=np.uint8)
    n = int(np.frombuffer(d[80:84].tobytes(), "<u4")[0])
    r = np.frombuffer(d[84:84 + 50 * n].tobytes(), dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    v = r["v"].reshape(-1, 3).astype(np.float64)
    u, i = np.unique(np.round(v, 5), axis=0, return_inverse=True)
    f = i.reshape(-1, 3)
    u = u - (u.max(0) + u.min(0)) / 2
    return u / np.linalg.norm(u, axis=1).mean(), f


def bol(v, f):
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1)
    u, i = np.unique(e, axis=0, return_inverse=True)
    m = (v[u[:, 0]] + v[u[:, 1]]) / 2
    a, b, c = (i[: len(f)] + len(v)), (i[len(f):2 * len(f)] + len(v)), (i[2 * len(f):] + len(v))
    p, q, r = f[:, 0], f[:, 1], f[:, 2]
    yeni = np.concatenate([np.stack(x, 1) for x in ((p, a, c), (a, q, b), (c, b, r), (a, b, c))])
    return np.concatenate([v, m]), yeni


def gurultu(p, olcek, tohum):
    """3B değer gürültüsü, -1..1."""
    g = np.random.default_rng(tohum).random((64, 64, 64)) * 2 - 1
    q = p * olcek + 100.0
    i = np.floor(q).astype(int)
    t = q - i
    t = t * t * (3 - 2 * t)
    s = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (t[:, 0] if dx else 1 - t[:, 0]) * (t[:, 1] if dy else 1 - t[:, 1]) * (t[:, 2] if dz else 1 - t[:, 2])
                s = s + w * g[(i[:, 0] + dx) % 64, (i[:, 1] + dy) % 64, (i[:, 2] + dz) % 64]
    return s


def normaller(v, f):
    n = np.zeros_like(v)
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    for k in range(3):
        np.add.at(n, f[:, k], fn)
    return n / np.linalg.norm(n, axis=1, keepdims=True)


def main(stl, out):
    v, f = stl_oku(stl)
    if np.einsum("ij,ij->i", v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])).sum() < 0:
        f = f[:, ::-1]
    for _ in range(2):
        v, f = bol(v, f)
    n = normaller(v, f)
    h = 0.014 * gurultu(v, 14, 1) + 0.008 * gurultu(v, 37, 2) + 0.0045 * gurultu(v, 90, 3) + 0.002 * gurultu(v, 210, 6)
    v = v + n * h[:, None]
    renk = np.clip(0.25 + 0.20 * gurultu(v, 9, 4) + 0.14 * gurultu(v, 31, 5) + 0.10 * gurultu(v, 120, 9), 0.05, 0.6)

    # kayalar: kameranın geçtiği kuşakta, güç yasası boyutlarla
    t = (1 + 5 ** 0.5) / 2
    ik = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], float)
    ik /= np.linalg.norm(ik, axis=1)[:, None]
    iff = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    ik, iff = bol(*bol(ik, iff))
    ik /= np.linalg.norm(ik, axis=1)[:, None]
    aci = np.arctan2(v[:, 1], v[:, 0])
    kusak = np.where((aci > -1.0) & (aci < 1.9) & (np.abs(v[:, 2]) < 0.75))[0]
    sec = rng.choice(kusak, 5200, replace=False)
    boy = np.minimum(0.0035 * rng.random(len(sec)) ** -0.55, 0.048)
    vs, fs, cs, taban = [v], [f], [renk], len(v)
    for k, (j, s) in enumerate(zip(sec, boy)):
        sekil = ik * (1 + 0.40 * gurultu(ik + k, 1.5, 8) + 0.16 * gurultu(ik + k, 4.5, 11))[:, None] * np.array((rng.uniform(0.8, 1.5), rng.uniform(0.7, 1.2), rng.uniform(0.45, 0.85)))
        q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
        if np.linalg.det(q) < 0:
            q[:, 0] = -q[:, 0]
        vs.append(sekil @ q.T * s + v[j] + n[j] * s * 0.12)
        fs.append(iff + taban)
        cs.append(np.clip(renk[j] + rng.normal(0, 0.08) + 0.08 * gurultu(ik + k, 5, 12), 0.07, 0.6))
        taban += len(ik)
    kaya_bas = len(v)
    v2, f2, renk2 = np.concatenate(vs), np.concatenate(fs), np.concatenate(cs)
    # arazi yumuşak, kayalar keskin yüzlü (köşe normalleri yüz normali)
    arazi = f2[: len(f)]
    kaya = f2[len(f):]
    ta = np.concatenate([v2[arazi], normaller(v, f)[arazi], renk2[arazi][..., None]], axis=2)
    fn = np.cross(v2[kaya[:, 1]] - v2[kaya[:, 0]], v2[kaya[:, 2]] - v2[kaya[:, 0]])
    fn /= np.linalg.norm(fn, axis=1, keepdims=True)
    tk = np.concatenate([v2[kaya], np.repeat(fn[:, None, :], 3, 1), renk2[kaya][..., None]], axis=2)
    np.concatenate([ta, tk]).astype("<f4").tofile(f"{out}/mesh.bin")

    yol = []
    for i in range(240):
        u = i / 239
        th = math.radians(-30 + 32 * u)
        r = 1.50 - 0.13 * u
        kam = (r * math.cos(th), r * math.sin(th), 0.20 - 0.08 * u)
        th2 = th + math.radians(23)
        hedef = (0.80 * math.cos(th2), 0.80 * math.sin(th2), 0.02)
        yol.append({"kam": kam, "hedef": hedef, "yukari": (math.cos(th), math.sin(th), 0.0)})
    gunes = np.array([0.55, -0.76, 0.34])
    json.dump({"fps": 30, "fov_dikey": 42, "gunes": (gunes / np.linalg.norm(gunes)).tolist(), "kareler": yol},
              open(f"{out}/sahne.json", "w"))
    print("üçgen:", len(ta) + len(tk), "kaya:", len(sec), "arazi köşesi:", kaya_bas)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
