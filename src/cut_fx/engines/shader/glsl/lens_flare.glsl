#version 330 core
// lens_flare.glsl - additive lens flare overlay transition
//
// Filepath: src/cut_fx/engines/shader/glsl/lens_flare.glsl
// Condensed Description: Additive lens-flare artifacts (central bloom, radial streaks,
//   ghost circles) composited over a clip-A-to-B cross-fade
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
// Helpers
// ---------------------------------------------------------------------------

// Smooth falloff – similar to a Gaussian but cheaper
float smoothFalloff(float dist, float radius) {
    float t = clamp(1.0 - dist / radius, 0.0, 1.0);
    return t * t * (3.0 - 2.0 * t); // smoothstep-like cubic
}

// Single streak along direction dir with half-angle width_rad
float streak(vec2 uv, vec2 origin, vec2 dir, float widthRad, float length) {
    vec2  delta    = uv - origin;
    float along    = dot(delta, dir);             // signed projection onto streak axis
    float perp     = length(delta - along * dir); // perpendicular distance
    float onAxis   = smoothFalloff(abs(along), length) * step(0.0, along);
    float narrow   = smoothFalloff(perp, widthRad);
    return onAxis * narrow;
}

// Ghost circle: thin bright ring at radius r from a displaced origin
float ghostRing(vec2 uv, vec2 center, float r, float thickness) {
    float dist = length(uv - center);
    float ring = smoothFalloff(abs(dist - r), thickness);
    return ring;
}

// ---------------------------------------------------------------------------
// Main
// ---------------------------------------------------------------------------
void main() {
    vec2 uv = vTexCoord;

    // --- Cross-fade base ---
    vec4 colorA = texture(uTextureA, uv);
    vec4 colorB = texture(uTextureB, uv);
    vec4 base   = mix(colorA, colorB, uProgress);

    // Flare intensity: bell curve peaking at progress == 0.5
    float intensity = sin(uProgress * 3.14159265);

    if (intensity < 0.001) {
        fragColor = base;
        return;
    }

    // Flare origin at screen centre (in UV space)
    vec2 origin = vec2(0.5, 0.5);

    // Aspect-ratio correction so distances are circular on screen
    float aspect = uResolution.x / uResolution.y;

    // UV in aspect-corrected space
    vec2 uvAR  = vec2((uv.x - 0.5) * aspect, uv.y - 0.5);
    vec2 orgAR = vec2(0.0, 0.0); // flare origin after centering

    // ---- Central bloom ----
    float centralDist = length(uvAR - orgAR);
    float bloom = smoothFalloff(centralDist, 0.12);
    float core  = smoothFalloff(centralDist, 0.025);

    vec3 flareColor = vec3(1.0, 0.97, 0.88); // warm white

    vec3 flare = flareColor * (bloom * 0.6 + core * 1.8);

    // ---- 6 radial streaks ----
    // Angles: 0, 30, 60, 90, 120, 150 degrees
    float[6] angles;
    angles[0] = 0.0;
    angles[1] = 0.5236;   // 30°
    angles[2] = 1.0472;   // 60°
    angles[3] = 1.5708;   // 90°
    angles[4] = 2.0944;   // 120°
    angles[5] = 2.6180;   // 150°

    for (int i = 0; i < 6; i++) {
        float a   = angles[i];
        vec2  dir = vec2(cos(a), sin(a));
        // Two opposing half-streaks per angle
        float s = streak(uvAR, orgAR,  dir, 0.004, 0.5)
                + streak(uvAR, orgAR, -dir, 0.004, 0.5);
        flare += flareColor * s * 0.35;
    }

    // ---- 5 ghost circles (lens internal reflections) ----
    // Ghosts appear at positions along the axis from origin to anti-origin
    // (in practice, along the axis toward the "opposite" of the light source;
    //  with origin at centre, we distribute them at small offsets for visual interest)
    float[5] ghostDist;
    ghostDist[0] = 0.08;
    ghostDist[1] = 0.15;
    ghostDist[2] = 0.24;
    ghostDist[3] = 0.35;
    ghostDist[4] = 0.50;

    float[5] ghostRadius;
    ghostRadius[0] = 0.04;
    ghostRadius[1] = 0.07;
    ghostRadius[2] = 0.03;
    ghostRadius[3] = 0.09;
    ghostRadius[4] = 0.05;

    vec3[5] ghostColors;
    ghostColors[0] = vec3(0.7, 0.8, 1.0);
    ghostColors[1] = vec3(1.0, 0.6, 0.4);
    ghostColors[2] = vec3(0.5, 1.0, 0.7);
    ghostColors[3] = vec3(0.9, 0.7, 1.0);
    ghostColors[4] = vec3(1.0, 0.9, 0.5);

    // Direction from origin toward top-right (arbitrary, creates nice spread)
    vec2 ghostAxis = normalize(vec2(0.4, 0.3));

    for (int i = 0; i < 5; i++) {
        vec2 ghostCenter = orgAR + ghostAxis * ghostDist[i];
        float g = ghostRing(uvAR, ghostCenter, ghostRadius[i], 0.006);
        flare += ghostColors[i] * g * 0.25;
    }

    // ---- Composite: additive blend of flare over base ----
    vec3 result = base.rgb + flare * intensity;

    fragColor = vec4(result, base.a);
}
