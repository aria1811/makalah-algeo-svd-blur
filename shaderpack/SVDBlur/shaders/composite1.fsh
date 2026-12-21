#version 330 compatibility
#include "/lib/settings.glsl"

// Pass 2: baca colortex1, tulis colortex0.
// Mode 2: blur vertikal. Mode 1: blur 2D penuh. Mode 0: salin.

uniform sampler2D colortex1;

/* DRAWBUFFERS:0 */

void main() {
    ivec2 size = textureSize(colortex1, 0);
    ivec2 p = ivec2(gl_FragCoord.xy);
    vec3 color;

#if BLUR_MODE == 2
    vec3 sum = vec3(0.0);
    float wsum = 0.0;
    for (int i = -BLUR_R; i <= BLUR_R; i++) {
        float w = exp(-float(i * i) / (2.0 * BLUR_SIGMA * BLUR_SIGMA));
        sum += w * texelFetch(colortex1, clamp(p + ivec2(0, i), ivec2(0), size - 1), 0).rgb;
        wsum += w;
    }
    color = sum / wsum;
#elif BLUR_MODE == 1
    vec3 sum = vec3(0.0);
    float wsum = 0.0;
    for (int y = -BLUR_R; y <= BLUR_R; y++) {
        for (int x = -BLUR_R; x <= BLUR_R; x++) {
            float w = exp(-float(x * x + y * y) / (2.0 * BLUR_SIGMA * BLUR_SIGMA));
            sum += w * texelFetch(colortex1, clamp(p + ivec2(x, y), ivec2(0), size - 1), 0).rgb;
            wsum += w;
        }
    }
    color = sum / wsum;
#else
    color = texelFetch(colortex1, p, 0).rgb;
#endif

    gl_FragData[0] = vec4(color, 1.0);
}
