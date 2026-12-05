#!/usr/bin/env python3
"""Bake one frame of header.frag into scripts/backdrop.webp for build.py to embed.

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
gl.drawArrays(gl.TRIANGLES, 0, 3); gl.finish();
</script></body></html>"""


def main() -> None:
    html = PAGE % {"w": W, "h": H, "pw": W * SCALE, "ph": H * SCALE, "phase": PHASE,
                   "frag": json.dumps((HERE / "header.frag").read_text())}
    png = Path(tempfile.mkdtemp()) / "backdrop.png"
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=shutil.which("google-chrome") or None,
            args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=SCALE)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.set_content(html)
        if errors:
            raise SystemExit("\n".join(errors))
        page.locator("#c").screenshot(path=str(png))
        browser.close()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(png), "-c:v", "libwebp",
                    "-quality", "82", str(HERE / "backdrop.webp")], check=True)
    shutil.rmtree(png.parent)
    print(f"backdrop.webp {(HERE / 'backdrop.webp').stat().st_size / 1e3:.0f} kB")


if __name__ == "__main__":
    main()
