#extension GL_OES_standard_derivatives : enable
// Header background for the profile README.
// A domain-warped noise field drawn as drifting contour lines on warm black.
// `u_phase` runs 0 -> 1 over one loop and every term below is periodic in it,
// so the rendered frames loop without a seam.
precision highp float;

uniform vec2 u_res;
uniform float u_phase;
uniform vec3 u_base;      // the plate
uniform vec3 u_ink_a;     // line colors, blended across the field
uniform vec3 u_ink_b;
uniform float u_vignette; // how much the edges darken

const float TAU = 6.28318530718;

float hash(vec2 p) {
  p = fract(p * vec2(123.34, 456.21));
  p += dot(p, p + 45.32);
  return fract(p.x * p.y);
}

float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), u.x),
             mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), u.x), u.y);
}

float fbm(vec2 p) {
  float v = 0.0, a = 0.5;
  mat2 r = mat2(0.8, 0.6, -0.6, 0.8);
  for (int i = 0; i < 4; i++) {
    v += a * noise(p);
    p = r * p * 2.02 + 17.0;
    a *= 0.5;
  }
  return v;
}

void main() {
  vec2 uv = gl_FragCoord.xy / u_res;
  uv.y = 1.0 - uv.y;
  vec2 p = (gl_FragCoord.xy - 0.5 * u_res) / u_res.y;

  // The loop: offsets travel once round a circle per phase.
  float a = TAU * u_phase;
  vec2 orbit = 0.4 * vec2(cos(a), sin(a));

  vec2 q = vec2(fbm(p * 1.05 + orbit), fbm(p * 1.05 + vec2(5.2, 1.3) - orbit));
  vec2 r = vec2(fbm(p * 1.05 + 2.2 * q + vec2(1.7, 9.2) + orbit.yx),
                fbm(p * 1.05 + 2.2 * q + vec2(8.3, 2.8)));
  float f = fbm(p * 1.05 + 2.4 * r);

  // Contour lines of f, drifting by whole bands per loop.
  float bands = 13.0;
  float v = f * bands - u_phase;
  float d = abs(fract(v) - 0.5) / fwidth(v);
  float line = 1.0 - clamp(d - 0.4, 0.0, 1.0);
  float halo = exp(-1.6 * abs(fract(v) - 0.5) * bands);  // a faint bloom beside each line

  // Quiet on the left where the type sits, fuller to the right.
  float stage = smoothstep(0.18, 0.78, uv.x);

  // Lines are a blend toward the ink, so the same code works on a dark or a light plate.
  vec3 ink = mix(u_ink_a, u_ink_b, smoothstep(0.25, 0.75, r.x));
  float lit = mix(0.06, 0.42, stage) * (0.45 + 0.9 * length(q - 0.5));
  float amount = 0.12 * stage * smoothstep(0.35, 0.85, f) + (line + 0.25 * halo) * lit;
  vec3 col = mix(u_base, ink, clamp(amount, 0.0, 1.0));

  // A soft vignette and a fixed dither against banding.
  col *= 1.0 - u_vignette * pow(length(uv - vec2(0.6, 0.5)) * 1.1, 2.0);
  col += (hash(gl_FragCoord.xy) - 0.5) / 255.0;

  gl_FragColor = vec4(col, 1.0);
}
