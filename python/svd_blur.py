# Eksperimen Tingkat 1: SVD pada kernel blur.

import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

SIZES = [9, 17, 33, 65]
KMAX = 10


# ---------- kernel ----------
def coords(n):
    r = (n - 1) // 2
    return np.arange(-r, r + 1, dtype=np.float64)


def gaussian(n):
    t = coords(n)
    g = np.exp(-t**2 / (2 * (n / 6) ** 2))   # jendela sekitar +-3 sigma
    k = np.outer(g, g)
    return k / k.sum()


def box(n):
    k = np.ones((n, n))
    return k / k.sum()


def disk(n):
    t = coords(n)
    x, y = np.meshgrid(t, t)
    k = (x**2 + y**2 <= t.max() ** 2).astype(np.float64)
    return k / k.sum()


KERNELS = {"gaussian": gaussian, "box": box, "disk": disk}


# ---------- SVD ----------
def factors(K, k):
    """Pasangan filter 1D (a_i, b_i) dengan K_k = sum a_i b_i^T, dinormalisasi ulang agar jumlahnya 1."""
    u, s, vt = np.linalg.svd(K)
    a = u[:, :k] * np.sqrt(s[:k])        # arah vertikal
    b = vt[:k] * np.sqrt(s[:k, None])    # arah horizontal
    total = sum(a[:, i].sum() * b[i].sum() for i in range(k))
    return a / total, b


def kernel_error(K, s, k):
    u, sv, vt = np.linalg.svd(K)
    Kk = (u[:, :k] * sv[:k]) @ vt[:k]
    measured = np.linalg.norm(K - Kk) / np.linalg.norm(K)
    predicted = np.sqrt(np.sum(s[k:] ** 2)) / np.sqrt(np.sum(s**2))
    return measured, predicted


# ---------- konvolusi ----------
def pad(img, r):
    return np.pad(img, ((r, r), (r, r), (0, 0)), mode="edge")


def full_blur(img, K):
    """Blur 2D penuh lewat FFT (kernel simetris, jadi korelasi = konvolusi)."""
    r = (K.shape[0] - 1) // 2
    H, W = img.shape[:2]
    p = pad(img, r)
    PH, PW = p.shape[:2]
    kp = np.zeros((PH, PW))
    kp[: K.shape[0], : K.shape[1]] = K
    F = np.fft.rfft2(kp)
    out = np.empty((H, W, 3), np.float32)
    for c in range(3):
        res = np.fft.irfft2(np.fft.rfft2(p[:, :, c]) * F, s=(PH, PW))
        out[:, :, c] = res[2 * r : 2 * r + H, 2 * r : 2 * r + W]
    return out


def sep_blur(img, a, b):
    """Dua pass: horizontal dengan b, lalu vertikal dengan a."""
    r = (len(a) - 1) // 2
    H, W = img.shape[:2]
    p = pad(img, r)
    tmp = np.zeros((H + 2 * r, W, 3), np.float32)
    for j, w in enumerate(b):
        tmp += np.float32(w) * p[:, j : j + W]
    out = np.zeros((H, W, 3), np.float32)
    for i, w in enumerate(a):
        out += np.float32(w) * tmp[i : i + H]
    return out


def rank_k_blur(img, a, b):
    return sum(sep_blur(img, a[:, i], b[i]) for i in range(a.shape[1]))


def mse_psnr(x, y):
    mse = float(np.mean((x.astype(np.float64) - y) ** 2))
    return mse, (float("inf") if mse == 0 else 10 * np.log10(255**2 / mse))


# ---------- gambar uji ----------
def load_images(folder, max_width):
    imgs = []
    for f in sorted(Path(folder).glob("*")):
        if f.suffix.lower() not in (".png", ".jpg", ".jpeg"):
            continue
        im = Image.open(f).convert("RGB")
        if im.width > max_width:
            im = im.resize((max_width, round(im.height * max_width / im.width)), Image.LANCZOS)
        imgs.append((f.stem, np.asarray(im, np.float32)))
    return imgs


def demo_image():
    rng = np.random.default_rng(0)
    H, W = 540, 960
    img = np.zeros((H, W, 3), np.float32) + 20
    yy, xx = np.mgrid[:H, :W]
    for _ in range(25):                               # titik terang kecil (obor/lava)
        y, x = rng.integers(0, H), rng.integers(0, W)
        img[(yy - y) ** 2 + (xx - x) ** 2 < 25] = [255, 200, 80]
    img[200:340, 300:660] = [90, 140, 70]             # blok dengan tepi tajam
    img[260:280, :] = [230, 230, 230]
    return [("demo", img)]


# ---------- main ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", default="screenshots")
    ap.add_argument("--out", default="results")
    ap.add_argument("--max-width", type=int, default=1280)
    ap.add_argument("--demo", action="store_true")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    # 1. nilai singular dan rank
    rows = []
    sv = {}
    for name, make in KERNELS.items():
        for n in SIZES:
            s = np.linalg.svd(make(n), compute_uv=False)
            sv[(name, n)] = s
            rows.append([name, n, np.linalg.matrix_rank(make(n))] + [f"{x:.6e}" for x in s[:5]] + [f"{s[1] / s[0]:.3e}"])
    with open(out / "singular_values.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["kernel", "N", "rank", "s1", "s2", "s3", "s4", "s5", "s2/s1"])
        w.writerows(rows)

    # 2. galat kernel: terukur vs prediksi Eckart-Young
    err_rows, worst = [], 0.0
    for name, make in KERNELS.items():
        for n in SIZES:
            K = make(n)
            for k in range(1, KMAX + 1):
                m, p = kernel_error(K, sv[(name, n)], k)
                worst = max(worst, abs(m - p))
                err_rows.append([name, n, k, f"{m:.6e}", f"{p:.6e}"])
    with open(out / "kernel_error.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["kernel", "N", "k", "measured", "predicted"])
        w.writerows(err_rows)
    print(f"selisih terbesar |terukur - prediksi| = {worst:.2e}")

    # 3. biaya teoretis (sampel per piksel)
    with open(out / "cost.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["N", "full_N2", "rank1_2N", "rank3_6N"])
        for n in SIZES:
            w.writerow([n, n * n, 2 * n, 6 * n])

    # 4. galat citra
    imgs = demo_image() if args.demo else load_images(args.images, args.max_width)
    if not imgs:
        raise SystemExit(f"Tidak ada gambar di '{args.images}'. Pakai --demo untuk uji tanpa gambar.")
    img_rows = []
    for stem, img in imgs:
        K = gaussian(33)
        a, b = factors(K, 1)
        diff = float(np.abs(full_blur(img, K) - sep_blur(img, a[:, 0], b[0])).max())
        print(f"{stem}: gaussian N=33, selisih maksimum penuh vs separabel = {diff:.2e} (skala 0-255)")
        for n in (17, 33, 65):
            K = disk(n)
            ref = full_blur(img, K)
            for k in range(1, 9):
                a, b = factors(K, k)
                mse, ps = mse_psnr(ref, rank_k_blur(img, a, b))
                img_rows.append([stem, "disk", n, k, f"{mse:.6e}", f"{ps:.3f}"])
    with open(out / "image_error.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["image", "kernel", "N", "k", "mse", "psnr_db"])
        w.writerows(img_rows)

    # ---------- gambar ----------
    plt.rcParams.update({"font.size": 8, "figure.dpi": 200})

    fig, ax = plt.subplots(figsize=(3.4, 2.4))
    for name, mk in (("gaussian", "o"), ("box", "s"), ("disk", "^")):
        s = sv[(name, 33)][:15]
        ax.semilogy(range(1, 16), np.maximum(s / s[0], 1e-18), mk + "-", ms=3, label=name)
    ax.set_xlabel("Indeks nilai singular i")
    ax.set_ylabel("Rasio σ_i / σ_1")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / "fig_singular_values.png")

    fig, ax = plt.subplots(figsize=(3.4, 2.4))
    for n, c in ((17, "C0"), (33, "C1"), (65, "C2")):
        sel = [r for r in err_rows if r[0] == "disk" and r[1] == n]
        ks = [r[2] for r in sel]
        ax.semilogy(ks, [float(r[4]) for r in sel], "-", c=c, label=f"prediksi, N={n}")
        ax.semilogy(ks, [float(r[3]) for r in sel], "o", c=c, ms=3, label=f"terukur, N={n}")
    ax.set_xlabel("Rank k")
    ax.set_ylabel("Galat Frobenius relatif")
    ax.legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(out / "fig_kernel_error.png")

    fig, ax = plt.subplots(figsize=(3.4, 2.4))
    for n in (17, 33, 65):
        ks = range(1, 9)
        vals = [np.mean([float(r[5]) for r in img_rows if r[2] == n and r[3] == k]) for k in ks]
        ax.plot(ks, vals, "o-", ms=3, label=f"N={n}")
    ax.set_xlabel("Rank k")
    ax.set_ylabel("PSNR rata-rata (dB)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / "fig_image_psnr.png")

    stem, img = imgs[0]
    K = disk(33)
    panels = [("Citra asli", img), ("Blur penuh (cakram, N=33)", full_blur(img, K))]
    for k in (1, 3):
        a, b = factors(K, k)
        panels.append((f"Rank-{k}", rank_k_blur(img, a, b)))
    fig, axs = plt.subplots(2, 2, figsize=(6.4, 4.2))
    for ax, (t, im) in zip(axs.ravel(), panels):
        ax.imshow(np.clip(im, 0, 255).astype(np.uint8))
        ax.set_title(t, fontsize=8)
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(out / "fig_image_visual.png")
    print("selesai ->", out.resolve())


if __name__ == "__main__":
    main()