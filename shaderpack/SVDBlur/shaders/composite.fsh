#version 330 compatibility
#include "/lib/settings.glsl"

// Pass 1: baca colortex0, tulis colortex1.
// Mode 2: blur horizontal. Mode 0 dan 1: hanya menyalin.

uniform sampler2D colortex0;

/*
const int colortex1Format = RGBA16F;
*/

/* DRAWBUFFERS:1 */

void main() {
    ivec2 size = textureSize(colortex0, 0);
    ivec2 p = ivec2(gl_FragCoord.xy);
    vec3 color;

#if BLUR_MODE == 2
    vec3 sum = vec3(0.0);
    float wsum = 0.0;
    for (int i = -BLUR_R; i <= BLUR_R; i++) {
        float w = exp(-float(i * i) / (2.0 * BLUR_SIGMA * BLUR_SIGMA));
        sum += w * texelFetch(colortex0, clamp(p + ivec2(i, 0), ivec2(0), size - 1), 0).rgb;
        wsum += w;
    }
    color = sum / wsum;
#else
    color = texelFetch(colortex0, p, 0).rgb;
#endif

    gl_FragData[0] = vec4(color, 1.0);
}
