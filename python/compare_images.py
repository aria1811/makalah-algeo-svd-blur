# Bandingkan dua gambar: selisih maksimum, MSE, dan PSNR (skala 0-255).

import sys

import numpy as np
from PIL import Image


def load(path):
    return np.asarray(Image.open(path).convert("RGB"), np.float64)


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Pemakaian: python compare_images.py gambar_a.png gambar_b.png")
    a, b = load(sys.argv[1]), load(sys.argv[2])
    if a.shape != b.shape:
        raise SystemExit(f"Ukuran gambar berbeda: {a.shape} vs {b.shape}")
    d = a - b
    mse = float(np.mean(d**2))
    psnr = float("inf") if mse == 0 else 10 * np.log10(255**2 / mse)
    print(f"selisih maksimum = {np.abs(d).max():.0f} (dari 255)")
    print(f"selisih rata-rata = {np.abs(d).mean():.4f}")
    print(f"MSE  = {mse:.6f}")
    print(f"PSNR = {psnr:.2f} dB")


if __name__ == "__main__":
    main()