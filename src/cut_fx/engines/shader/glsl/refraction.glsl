#version 330 core
// refraction.glsl - glass/water-lens warp transition
//
// Filepath: src/cut_fx/engines/shader/glsl/refraction.glsl
// Condensed Description: Screen-space refraction warp via hash-derived UV distortion
// Architecture Layer: Engine / Shader
// Environment: Local
// Script Hierarchy: cut_fx.engines.shader
// Dependencies: Internal: none / External: OpenGL ES 3.0 / moderngl
// Exposes: fragment shader main()
// Configuration: uProgress controls transition progress 0.0->1.0

// Uniforms provided by ShaderEngine.runner
uniform sampler2D uTextureA;   // outgoing clip frame
uniform sampler2D uTextureB;   // incoming clip frame
uniform float     uProgress;   // 0.0 (full A) -> 1.0 (full B)
uniform vec2      uResolution; // viewport dimensions in pixels

in  vec2 vTexCoord;  // normalised [0,1] UV from vertex shader
out vec4 fragColor;

// ---------------------------------------------------------------------------
// Hash-based smooth noise helpers (no external texture needed)
// ---------------------------------------------------------------------------

// 2-D → 1-D hash – fast, uniform spread over [0,1)
float hash21(vec2 p) {
    p = fract(p * vec2(127.1, 311.7));
    p += dot(p, p + 19.19);
    return fract(p.x * p.y);
}

// Bilinearly-interpolated value noise in [−1, +1]
float valueNoise(vec2 uv) {
    vec2 i = floor(uv);
    vec2 f = fract(uv);
    // Quintic interpolation for smooth derivatives
    vec2 u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);

    float a = hash21(i + vec2(0.0, 0.0));
    float b = hash21(i + vec2(1.0, 0.0));
    float c = hash21(i + vec2(0.0, 1.0));
    float d = hash21(i + vec2(1.0, 1.0));

    return mix(mix(a, b, u.x), mix(c, d, u.x), u.y) * 2.0 - 1.0;
}

// Two-octave fBm used as a distortion field
vec2 distortionField(vec2 uv, float seed) {
    float scale = 6.0;
    float nx = valueNoise(uv * scale + vec2(seed, 0.0))
             + 0.5 * valueNoise(uv * scale * 2.0 + vec2(seed + 17.3, 0.0));
    float ny = valueNoise(uv * scale + vec2(0.0, seed + 5.7))
             + 0.5 * valueNoise(uv * scale * 2.0 + vec2(0.0, seed + 22.1));
    return vec2(nx, ny) / 1.5; // normalise to roughly [-1, +1]
}

// ---------------------------------------------------------------------------
// Main
// ---------------------------------------------------------------------------
void main() {
    vec2 uv = vTexCoord;

    // Displacement amplitude: zero at 0 and 1, peaks at 0.5
    // Using a smooth bell shaped by sin to avoid harsh ramps
    float bell      = sin(uProgress * 3.14159265);
    float amplitude = 0.06 * bell;  // max ~6% of frame width

    // Unique seeds so X and Y distortions are independent
    vec2 disp = distortionField(uv, uProgress * 3.0);

    // Distorted UV lookup for clip B – as progress grows, we apply
    // more displacement so clip B "refracts" into view
    vec2 uvB = uv + disp * amplitude;

    // Clip A lookup is undisplaced (it's departing, so it stays still)
    // but we add a subtle counter-distortion to make the glass feel real
    vec2 uvA = uv - disp * amplitude * 0.3;

    // Clamp to [0,1] to avoid texture wrap artefacts
    uvA = clamp(uvA, 0.0, 1.0);
    uvB = clamp(uvB, 0.0, 1.0);

    vec4 colorA = texture(uTextureA, uvA);
    vec4 colorB = texture(uTextureB, uvB);

    // Cross-fade A→B driven by uProgress
    fragColor = mix(colorA, colorB, uProgress);
}
