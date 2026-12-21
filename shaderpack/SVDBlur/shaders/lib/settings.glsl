#ifndef SETTINGS_GLSL
#define SETTINGS_GLSL

// Mode blur: 0 = mati (hanya salin), 1 = blur 2D penuh, 2 = separabel (dua pass 1D)
#define BLUR_MODE 2 //[0 1 2]
// Ukuran kernel N x N (ganjil)
#define BLUR_N 33 //[9 17 33 65 129]

const int BLUR_R = (BLUR_N - 1) / 2;
const float BLUR_SIGMA = float(BLUR_N) / 6.0;   // jendela sekitar +-3 sigma

#endif
