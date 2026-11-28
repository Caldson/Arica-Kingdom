"""Probe: instancing throughput + CJK text via moderngl_window TextWriter + FBO screenshot."""
import time
import numpy as np
import moderngl
import moderngl_window as mglw
from PIL import Image

VS = """
#version 330
uniform mat4 mvp;
in vec3 in_pos;
in vec3 in_norm;
in vec3 i_offset;
in vec3 i_scale;
in vec3 i_color;
out vec3 v_norm;
out vec3 v_color;
void main() {
    vec3 p = in_pos * i_scale + i_offset;
    gl_Position = mvp * vec4(p, 1.0);
    v_norm = in_norm;
    v_color = i_color;
}
"""

FS = """
#version 330
in vec3 v_norm;
in vec3 v_color;
out vec4 f_color;
void main() {
    float d = max(dot(normalize(v_norm), normalize(vec3(0.4, 0.9, 0.3))), 0.0);
    f_color = vec4(v_color * (0.35 + 0.65 * d), 1.0);
}
"""

CUBE = np.array([
    # x,y,z, nx,ny,nz
    -0.5,-0.5, 0.5, 0,0,1,   0.5,-0.5, 0.5, 0,0,1,   0.5, 0.5, 0.5, 0,0,1,
    -0.5,-0.5, 0.5, 0,0,1,   0.5, 0.5, 0.5, 0,0,1,  -0.5, 0.5, 0.5, 0,0,1,
     0.5,-0.5,-0.5, 0,0,-1, -0.5,-0.5,-0.5, 0,0,-1, -0.5, 0.5,-0.5, 0,0,-1,
     0.5,-0.5,-0.5, 0,0,-1, -0.5, 0.5,-0.5, 0,0,-1,  0.5, 0.5,-0.5, 0,0,-1,
    -0.5, 0.5,-0.5, 0,0.6,0.8, -0.5, 0.5, 0.5, 0,0.6,0.8, 0.5, 0.5, 0.5, 0,0.6,0.8,
    -0.5, 0.5,-0.5, 0,0.6,0.8,  0.5, 0.5, 0.5, 0,0.6,0.8, 0.5, 0.5,-0.5, 0,0.6,0.8,
], dtype="f4")


def perspective(fovy, aspect, near, far):
    f = 1.0 / np.tan(np.radians(fovy) / 2)
    m = np.zeros((4, 4), dtype="f4")
    m[0, 0] = f / aspect
    m[1, 1] = f
    m[2, 2] = (far + near) / (near - far)
    m[2, 3] = (2 * far * near) / (near - far)
    m[3, 2] = -1
    return m


def look_at(eye, target, up=(0, 1, 0)):
    eye = np.array(eye, "f4"); target = np.array(target, "f4"); up = np.array(up, "f4")
    f = target - eye; f /= np.linalg.norm(f)
    s = np.cross(f, up); s /= np.linalg.norm(s)
    u = np.cross(s, f)
    m = np.eye(4, dtype="f4")
    m[0, :3] = s; m[1, :3] = u; m[2, :3] = -f
    m[0, 3] = -np.dot(s, eye); m[1, 3] = -np.dot(u, eye); m[2, 3] = np.dot(f, eye)
    return m


class Probe(mglw.WindowConfig):
    gl_version = (3, 3)
    title = "probe"
    window_size = (1280, 720)
    resource_dir = "."
    vsync = False

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        ctx = self.ctx
        print("GL:", ctx.info["GL_VERSION"], "|", ctx.info.get("GL_RENDERER"))
        self.prog = ctx.program(vertex_shader=VS, fragment_shader=FS)
        vbo = ctx.buffer(CUBE.tobytes())
        self.prog["mvp"].write((perspective(60, 1280 / 720, 0.1, 5000) @ look_at((40, 30, 40), (0, 0, 0))).astype("f4").tobytes(order="F"))
        rng = np.random.default_rng(1)
        n = 200_000
        inst = np.zeros(n, dtype=[("o", "f4", 3), ("s", "f4", 3), ("c", "f4", 3)])
        inst["o"] = rng.uniform(-600, 600, (n, 3)) * [1, 0.0, 1]
        inst["o"][:, 1] = rng.uniform(0, 40, n)
        inst["s"] = rng.uniform(2, 8, (n, 3))
        inst["c"] = rng.uniform(0.2, 1.0, (n, 3))
        ibo = ctx.buffer(inst.tobytes())
        self.vao = ctx.vertex_array(self.prog, [(vbo, "3f 3f", "in_pos", "in_norm"), (ibo, "3f 3f 3f/i", "i_offset", "i_scale", "i_color")])
        self.fbo = ctx.framebuffer(color_attachments=[ctx.texture((1280, 720), 4)], depth_attachment=ctx.depth_texture((1280, 720)))
        
        self.frames = 0
        self.t0 = None

    def on_render(self, time_s, frametime):
        if self.t0 is None:
            self.t0 = time.perf_counter()
        self.fbo.use()
        self.ctx.clear(0.05, 0.1, 0.2)
        self.ctx.enable(moderngl.DEPTH_TEST)
        self.vao.render(moderngl.TRIANGLES, instances=200_000)
        self.frames += 1
        if self.frames == 60:
            dt = time.perf_counter() - self.t0
            print(f"60 frames with 200k instances: {dt*1000:.1f} ms -> {60/dt:.1f} fps")
            self.fbo.use()
            data = self.fbo.read(components=3)
            Image.frombytes("RGB", (1280, 720), data).transpose(Image.FLIP_TOP_BOTTOM).save("probe_out.png")
            print("saved probe_out.png")
            self.wnd.close()


if __name__ == "__main__":
    mglw.run_window_config(Probe, args=[])



