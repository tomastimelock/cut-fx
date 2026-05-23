#version 330 core
// warp.glsl - polar-coordinate radial twist transition
//
// Filepath: src/cut_fx/engines/shader/glsl/warp.glsl
// Condensed Description: Radial twist around frame centre; clip A twists up to 2π
//   then untwists while clip B fades in, magnitude proportional to (1 - distance)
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
// Constants
// ---------------------------------------------------------------------------
const float TWO_PI = 6.28318530717958647692;
const float PI     = 3.14159265358979323846;

// ---------------------------------------------------------------------------
// Main
// ---------------------------------------------------------------------------
void main() {
    vec2 uv     = vTexCoord;
    vec2 center = vec2(0.5, 0.5);

    // Aspect-ratio correction so the polar transform is circular on screen
    float aspect = uResolution.x / uResolution.y;

    // Offset from centre in aspect-corrected space
    vec2 delta = vec2((uv.x - 0.5) * aspect, uv.y - 0.5);

    // Normalised distance from centre (0 at centre, ~0.5 at corners of a
    // 1:1 frame; we cap at 1.0 so the formula is well-behaved)
    float dist = length(delta);

    // Twist schedule: angle ramps 0 → 2π over the first half of progress,
    // then untwists 2π → 0 over the second half.
    // This creates a "wind-up then release" feel.
    float halfProgress = uProgress * 2.0;
    float twistAngle;
    if (uProgress <= 0.5) {
        twistAngle = halfProgress * TWO_PI;           // 0 → 2π
    } else {
        twistAngle = (2.0 - halfProgress) * TWO_PI;   // 2π → 0
    }

    // Twist magnitude: stronger at centre (where dist ≈ 0), falls to
    // zero at a radius of 0.5 (half the normalised frame height).
    // Clamp prevents negative values at large distances.
    float twistStrength = clamp(1.0 - dist / 0.5, 0.0, 1.0);
    float theta         = twistAngle * twistStrength;

    // Rotate delta by theta to find the original sample position for clip A
    float cosT = cos(theta);
    float sinT = sin(theta);
    vec2  rotatedDelta = vec2(
        cosT * delta.x - sinT * delta.y,
        sinT * delta.x + cosT * delta.y
    );

    // Convert back to UV space (undo aspect correction)
    vec2 uvA = vec2(rotatedDelta.x / aspect + 0.5, rotatedDelta.y + 0.5);

    // Clip B uses the inverse rotation (untwist in the other direction) —
    // this creates a counter-rotating reveal that feels dynamic.
    vec2 rotatedDeltaB = vec2(
        cosT * delta.x + sinT * delta.y,
       -sinT * delta.x + cosT * delta.y
    );
    vec2 uvB = vec2(rotatedDeltaB.x / aspect + 0.5, rotatedDeltaB.y + 0.5);

    // Clamp to [0,1] — areas outside the frame show the border pixel colour.
    uvA = clamp(uvA, 0.0, 1.0);
    uvB = clamp(uvB, 0.0, 1.0);

    vec4 colorA = texture(uTextureA, uvA);
    vec4 colorB = texture(uTextureB, uvB);

    // Linear cross-fade A→B; the twist distortion provides visual momentum
    fragColor = mix(colorA, colorB, uProgress);
}
