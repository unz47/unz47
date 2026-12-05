#!/usr/bin/env python3
"""Bake one frame of header.frag per theme into scripts/backdrop-<theme>.webp for build.py.

GitHub shows README images through <img>, where a shader cannot run, so the header
carries a still of it under the (CSS-animated) clockwork.

Needs: playwright (with Chrome/Chromium) and ffmpeg built with libwebp.
Run:   python3 scripts/render_backdrop.py && python3 scripts/build.py
"""

import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

from palette import HEADER

HERE = Path(__file__).resolve().parent
W, H, SCALE = 800, 260, 2  # the header's size, and the pixel density the still is baked at
PHASE = 0.0                # which moment of the shader's loop to keep

PAGE = """<!doctype html><html><body style="margin:0">
<canvas id="c" width="%(pw)d" height="%(ph)d" style="width:%(w)dpx;height:%(h)dpx;display:block"></canvas>
<script>
const gl = document.getElementById('c').getContext('webgl', {preserveDrawingBuffer: true});
gl.getExtension('OES_standard_derivatives');
const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
  if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); return s; };
const prog = gl.createProgram();
gl.attachShader(prog, sh(gl.VERTEX_SHADER, 'attribute vec2 p;void main(){gl_Position=vec4(p,0,1);}'));
gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, %(frag)s));
gl.linkProgram(prog); gl.useProgram(prog);
gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 3,-1, -1,3]), gl.STATIC_DRAW);
gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
gl.uniform2f(gl.getUniformLocation(prog, 'u_res'), %(pw)d, %(ph)d);
gl.uniform1f(gl.getUniformLocation(prog, 'u_phase'), %(phase)f);
gl.uniform3f(gl.getUniformLocation(prog, 'u_base'), %(base)s);
gl.uniform3f(gl.getUniformLocation(prog, 'u_ink_a'), %(ink_a)s);
gl.uniform3f(gl.getUniformLocation(prog, 'u_ink_b'), %(ink_b)s);
gl.uniform1f(gl.getUniformLocation(prog, 'u_vignette'), %(vignette)f);
gl.drawArrays(gl.TRIANGLES, 0, 3); gl.finish();
</script></body></html>"""


def rgb(hex_color: str) -> str:
    return ", ".join(f"{int(hex_color[i:i + 2], 16) / 255:.4f}" for i in (1, 3, 5))


def main() -> None:
    frag = json.dumps((HERE / "header.frag").read_text())
    tmp = Path(tempfile.mkdtemp())
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=shutil.which("google-chrome") or None,
            args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        for name, c in HEADER.items():
            page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=SCALE)
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.set_content(PAGE % {
                "w": W, "h": H, "pw": W * SCALE, "ph": H * SCALE, "phase": PHASE, "frag": frag,
                "base": rgb(c["plate"]), "ink_a": rgb(c["line_a"]), "ink_b": rgb(c["line_b"]),
                "vignette": c["vignette"]})
            if errors:
                raise SystemExit("\n".join(errors))
            png = tmp / f"{name}.png"
            page.locator("#c").screenshot(path=str(png))
            out = HERE / f"backdrop-{name}.webp"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(png), "-c:v", "libwebp",
                            "-quality", "82", str(out)], check=True)
            print(f"{out.name} {out.stat().st_size / 1e3:.0f} kB")
        browser.close()
    shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
