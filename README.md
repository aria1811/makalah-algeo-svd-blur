# Penerapan Dekomposisi Nilai Singular pada Optimasi Blur Separabel untuk Shader Minecraft Java Edition

Kode, data, dan hasil eksperimen untuk makalah IF2123 Aljabar Linier dan Geometri, Institut Teknologi Bandung, Semester I 2026/2027.

**Penulis:** Diandra Aria Yufana (13525113)

## Ringkasan

Blur dengan kernel N×N membutuhkan N² pembacaan tekstur per piksel. Proyek ini memakai dekomposisi nilai singular (SVD) untuk menguraikan kernel menjadi pasangan filter 1D. Kernel Gaussian berpangkat 1, sehingga dua pass 1D setara dengan blur 2D penuh dan hanya membutuhkan 2N pembacaan.

| N | Blur penuh (ms) | Blur separabel (ms) |
|---:|---:|---:|
| 9 | 1,37 | 1,39 |
| 17 | 1,68 | 1,40 |
| 33 | 3,32 | 1,39 |
| 65 | 10,02 | 1,40 |
| 129 | 42,03 | 1,57 |

Frametime rata-rata pada resolusi 2560×1440. Baseline tanpa blur 1,34 ms.

## Struktur Repositori

| Folder | Isi |
|---|---|
| `python/` | Program analisis (lihat tabel di bawah) |
| `shaderpack/` | Shader pack SVDBlur (`SVDBlur.zip`) beserta kode sumbernya |
| `data/` | Bacaan FPS mentah (`frametime.csv`) |
| `results/` | Keluaran program berupa CSV dan grafik |
| `screenshots/` | Empat tangkapan layar untuk Eksperimen 1 |
| `screenshots_shader/` | Tangkapan layar blur penuh dan separabel (N = 33) |

| Program | Fungsi |
|---|---|
| `svd_blur.py` | Eksperimen 1: SVD kernel, galat aproksimasi, dan galat citra |
| `extra_kernels.py` | Eksperimen 1b: Gaussian terpotong, anisotropik, dan cakram |
| `plot_frametime.py` | Ringkasan dan grafik frametime |
| `compare_images.py` | Selisih dua gambar (maksimum, rata-rata, MSE, PSNR) |

## Menjalankan Program

Diuji dengan Python 3.14.1, NumPy 2.3.5, Matplotlib 3.10.7, dan Pillow 12.0.0. Jalankan dari folder utama repositori.

```bash
pip install numpy matplotlib pillow

python python/svd_blur.py --images screenshots --out results
python python/extra_kernels.py --out results
python python/plot_frametime.py data/frametime.csv --out results
python python/compare_images.py screenshots_shader/penuh_N33.png screenshots_shader/separabel_N33.png
```

## Memakai Shader

1. Pasang Minecraft Java Edition dengan Fabric, Sodium, dan Iris.
2. Salin `shaderpack/SVDBlur.zip` tanpa diekstrak ke folder `shaderpacks`.
3. Di dalam game, buka menu Shader Packs lalu pilih SVDBlur.
4. Buka Shader Pack Settings dan atur opsinya.

| Opsi | Nilai |
|---|---|
| Blur mode | `0` tanpa blur, `1` blur 2D penuh, `2` separabel |
| Kernel size (N) | `9`, `17`, `33`, `65`, `129` |

Blur diterapkan ke seluruh layar karena tujuannya pengukuran, bukan tampilan. Blur penuh dengan N besar sangat membebani GPU.

## Lingkungan Uji

- Minecraft Java Edition 26.1.2, Fabric Loader 0.20.1, Iris 1.11.4+26.1, Sodium 0.9.2
- GPU NVIDIA GeForce RTX 5080, driver 621.47
- CPU AMD Ryzen 9 9950X3D, RAM 64 GB, Windows 11 26H2
- 2560×1440 exclusive fullscreen, V-Sync mati, FPS unlimited, render distance 16, FOV 85
