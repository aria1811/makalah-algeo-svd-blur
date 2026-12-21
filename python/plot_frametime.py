# Olah log FPS menjadi frametime (ms) dan buat grafik.

import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--out", default="results")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    stats = {}   # (mode, N) -> (rata-rata ms, simpangan baku ms)
    for r in csv.DictReader(open(args.csv)):
        fps = [float(r[f"fps{i}"]) for i in range(1, 6) if r.get(f"fps{i}")]
        if not fps:
            continue
        ms = 1000.0 / np.array(fps)
        stats[(r["mode"], int(r["N"]))] = (ms.mean(), ms.std(ddof=1) if len(ms) > 1 else 0.0)

    base = stats[("off", 0)][0]
    Ns = sorted({n for m, n in stats if m != "off"})
    rows = []
    for n in Ns:
        full, sep = stats.get(("full", n)), stats.get(("separable", n))
        if full and sep:
            cf, cs = full[0] - base, sep[0] - base
            rows.append([n, f"{full[0]:.3f}", f"{sep[0]:.3f}", f"{cf:.3f}", f"{cs:.3f}", f"{cf / cs:.2f}" if cs > 0 else "NA"])
    with open(out / "frametime_summary.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["N", "full_ms", "separable_ms", "full_blur_cost_ms", "sep_blur_cost_ms", "cost_ratio"])
        w.writerows(rows)

    plt.rcParams.update({"font.size": 8, "figure.dpi": 200})
    fig, ax = plt.subplots(figsize=(3.4, 2.6))
    for mode, mk in (("full", "o"), ("separable", "s")):
        ns = [n for n in Ns if (mode, n) in stats]
        ms = [stats[(mode, n)][0] for n in ns]
        sd = [stats[(mode, n)][1] for n in ns]
        ax.errorbar(ns, ms, yerr=sd, fmt=mk + "-", ms=3, capsize=2, label="penuh" if mode == "full" else "separabel")
    ax.axhline(base, ls=":", c="gray", label="tanpa blur")
    ax.set_xscale("log", base=2)
    ax.set_yscale("log")
    ax.set_xlabel("Ukuran kernel N")
    ax.set_ylabel("Frametime (ms)")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(out / "fig_frametime.png")
    print("selesai ->", out.resolve())


if __name__ == "__main__":
    main()