#version 330 core
// dissolve.glsl - pixel-dissolve threshold transition
//
// Filepath: src/cut_fx/engines/shader/glsl/dissolve.glsl
// Condensed Description: Random pixel-by-pixel dissolve from clip A to clip B;
//   each pixel flips independently when its hash value crosses the progress threshold
// Architecture Layer: Engine / Shader
// Environment: Local
// Script Hierarchy: cut_fx.engines.shader
// Dependencies: Internal: none / External: OpenGL ES 3.0 / moderngl
// Exposes: fragment shader main()
// Configuration: uProgress controls transition progress 0.0->1.0

uniform sampler2D uTextureA;
uniform sampler2D uTextureB;
uniform float     uProgress;
uniform vec2      uResolution;

in  vec2 vTexCoord;
out vec4 fragColor;

// ---------------------------------------------------------------------------
// Hash helpers
// ---------------------------------------------------------------------------

// High-quality 2-D hash based on Jarzynski & Olano (2020)
// Returns a pseudo-random float in [0, 1) for each unique UV pixel address
float hash2(vec2 p) {
    // Map to integer-like coordinates for stability at sub-pixel scale
    uvec2 q = uvec2(uvec2(p * uResolution));
    // PCG-like hash
    uint  n = q.x * 1664525u + q.y * 1013904223u + 1442695040888963407u;
    n = (n ^ (n >> 16u)) * 0x45d9f3bu;
    n = (n ^ (n >> 16u)) * 0x45d9f3bu;
    n = n ^ (n >> 16u);
    return float(n) / 4294967296.0;
}

// ---------------------------------------------------------------------------
// Main
// ---------------------------------------------------------------------------
void main() {
    vec2 uv = vTexCoord;

    // Per-pixel random threshold in [0, 1]
    float threshold = hash2(uv);

    // Softness band: pixels near the threshold edge get a smooth blend
    // instead of a hard binary flip, preventing jagged transitions.
    const float SOFTNESS = 0.05;

    // smoothstep over [progress - softness, progress + softness]:
    // - below the lower bound  → threshold not yet reached → show A  (0.0)
    // - above the upper bound  → threshold already passed  → show B  (1.0)
    // - inside the band        → smooth interpolation
    float mixFactor = smoothstep(
        uProgress - SOFTNESS,
        uProgress + SOFTNESS,
        threshold
    );

    vec4 colorA = texture(uTextureA, uv);
    vec4 colorB = texture(uTextureB, uv);

    fragColor = mix(colorA, colorB, mixFactor);
}
