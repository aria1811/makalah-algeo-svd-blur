# Eksperimen 1b: kernel tambahan dan energi nilai singular.

import argparse
import csv
from pathlib import Path

import numpy as np


def grid(n):
    t = np.arange(n, dtype=np.float64) - (n - 1) / 2
    return np.meshgrid(t, t)


def norm(k):
    return k / k.sum()


def gaussian(n):
    x, y = grid(n)
    return norm(np.exp(-(x**2 + y**2) / (2 * (n / 6) ** 2)))


def gaussian_cut(n):
    """Gaussian yang dipotong melingkar pada jari-jari (n-1)/2."""
    x, y = grid(n)
    k = np.exp(-(x**2 + y**2) / (2 * (n / 6) ** 2))
    k[x**2 + y**2 > ((n - 1) / 2) ** 2] = 0
    return norm(k)


def gaussian_aniso(n, sx, sy, deg=0.0):
    """Gaussian anisotropik (sx, sy), diputar sebesar deg derajat."""
    x, y = grid(n)
    a = np.deg2rad(deg)
    u = x * np.cos(a) + y * np.sin(a)
    v = -x * np.sin(a) + y * np.cos(a)
    return norm(np.exp(-(u**2 / (2 * sx**2) + v**2 / (2 * sy**2))))


def disk(n):
    x, y = grid(n)
    return norm((x**2 + y**2 <= ((n - 1) / 2) ** 2).astype(float))


def summary(name, K):
    s = np.linalg.svd(K, compute_uv=False)
    e = np.cumsum(s**2) / np.sum(s**2)          # energi kumulatif
    eps = lambda k: float(np.sqrt(max(0.0, 1 - e[k - 1])))   # galat Frobenius relatif
    k99 = int(np.searchsorted(e, 0.99) + 1)
    k999 = int(np.searchsorted(e, 0.999) + 1)
    return [name, K.shape[0], np.linalg.matrix_rank(K), f"{s[1] / s[0]:.4e}",
            f"{eps(1):.4f}", f"{eps(3):.4f}", k99, k999]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    rows = []
    for n in (17, 33, 65):
        rows += [
            summary("gaussian", gaussian(n)),
            summary("gaussian_terpotong_melingkar", gaussian_cut(n)),
            summary("gaussian_anisotropik_sejajar_sumbu", gaussian_aniso(n, n / 6, n / 18, 0)),
            summary("gaussian_anisotropik_45derajat", gaussian_aniso(n, n / 6, n / 18, 45)),
            summary("cakram", disk(n)),
        ]
    with open(out / "extra_kernels.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["kernel", "N", "rank", "s2/s1", "eps_k1", "eps_k3", "k_energi99", "k_energi99_9"])
        w.writerows(rows)
    for r in rows:
        print(*r)


if __name__ == "__main__":
    main()