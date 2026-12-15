"""Dirham Desk cinematic Reel engine (house style v2).
Rules: ledger-line ground, act fields (green -> cream turn -> green), one gold accent, Montserrat,
five type sizes, one left edge, hard cuts between acts, content slides/fades within scenes."""
import cairocffi as cairo, numpy as np, math, subprocess, os, wave

W, H, FPS = 1080, 1920, 30
LEFT = 96
# type scale (px): figure, display, title, label, note
FIG, DISP, TITLE, LABEL, NOTE = 200, 104, 68, 36, 30
FONT = "Montserrat"
GOLD = (0.79, 0.64, 0.15); GOLD_DK = (0.58, 0.45, 0.06); WHITE = (1, 1, 1)
MINT = (0.84, 0.89, 0.86); RED = (0.84, 0.25, 0.22); OK = (0.36, 0.74, 0.50); OK_DK = (0.10, 0.48, 0.28)
GREEN = (0.059, 0.298, 0.227); CREAM = (0.965, 0.945, 0.89); INK_DK = (0.07, 0.20, 0.16)
FIELDS = {"green": (GREEN, WHITE, MINT, GOLD), "cream": (CREAM, INK_DK, (0.30, 0.40, 0.36), GOLD_DK)}
_POSES = {}


MASCOT_3D = "/home/claude/mrd3d/mr-dirham-3d-thumbs.png"


def pose(p):
    if "3d" not in _POSES:
        _POSES["3d"] = cairo.ImageSurface.create_from_png(MASCOT_3D)
    return _POSES["3d"]


clamp = lambda x: max(0.0, min(1.0, x))
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def back(t, s=1.6): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def prog(t, a, b): return clamp((t - a) / (b - a))


class Ctx:
    def __init__(self, c, field, lt):
        self.c = c; self.lt = lt
        self.bg, self.ink, self.ink2, self.accent = FIELDS[field]

    def font(self, size, bold=True):
        self.c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
        self.c.set_font_size(size)

    def width(self, s, size, bold=True, track=0):
        self.font(size, bold); return self.c.text_extents(s)[4] + track * (len(s) - 1)

    def text(self, s, x, y, size, col, a=1.0, bold=True, align="l", track=0):
        c = self.c; self.font(size, bold)
        w = self.width(s, size, bold, track)
        x0 = x - w / 2 if align == "c" else (x - w if align == "r" else x)
        c.set_source_rgba(*col, a)
        if track:
            for ch in s:
                c.move_to(x0, y); c.show_text(ch); x0 += c.text_extents(ch)[4] + track
        else:
            c.move_to(x0, y); c.show_text(s)
        return w

    def rich(self, parts, x, y, size, t0, dur=0.45, bold=True, align="l"):
        """Slide-up reveal of a line made of (text, colour) parts."""
        p = ease_out(prog(self.lt, t0, t0 + dur))
        if p <= 0: return
        total = sum(self.width(s, size, bold) for s, _ in parts)
        x0 = x - total / 2 if align == "c" else x
        c = self.c; c.save(); c.rectangle(0, y - size * 1.0, W, size * 1.3); c.clip()
        for s, col in parts:
            x0 += self.text(s, x0, y + (1 - p) * size * 0.8, size, col, p, bold)
        c.restore()

    def line(self, s, x, y, size, t0, col=None, bold=True, align="l", track=0, dur=0.45):
        p = ease_out(prog(self.lt, t0, t0 + dur))
        if p <= 0: return
        c = self.c; c.save(); c.rectangle(0, y - size * 1.0, W, size * 1.3); c.clip()
        self.text(s, x, y + (1 - p) * size * 0.8, size, col or self.ink, p, bold, align, track)
        c.restore()

    def label(self, s, y, t0, x=LEFT):
        self.line(s.upper(), x, y, LABEL, t0, self.ink2, True, track=LABEL * 0.18)

    def pop(self, t0, dur=0.4):
        return back(prog(self.lt, t0, t0 + dur))

    def chip(self, s, x, y, col, t0, filled=False, size=LABEL + 8):
        sc = self.pop(t0)
        if sc <= 0: return
        w = self.width(s, size) + size * 1.4; h = size * 1.9
        c = self.c; c.save(); c.translate(x + w / 2, y + h / 2); c.scale(sc, sc)
        rr(c, -w / 2, -h / 2, w, h, h / 2)
        if filled:
            c.set_source_rgba(*col, clamp(sc)); c.fill()
            self.text(s, 0, size * 0.36, size, self.bg if col != RED else WHITE, clamp(sc), align="c")
        else:
            c.set_source_rgba(*col, clamp(sc)); c.set_line_width(5); c.stroke()
            self.text(s, 0, size * 0.36, size, col, clamp(sc), align="c")
        c.restore()
        return w

    def mascot(self, p, cx, cy, scale, t0, from_dx=0, from_dy=300, bob=True):
        k = back(prog(self.lt, t0, t0 + 0.55))
        if k <= 0.01: return
        img = pose(p); c = self.c
        scale *= 0.92
        cy += (1 - k) * from_dy; cx += (1 - k) * from_dx
        bobv = math.sin(self.lt * 3.2) * 8 if bob else 0
        # soft floor shadow
        c.save(); c.translate(cx, cy + img.get_height() * scale * 0.5 + 6); c.scale(1, 0.14)
        sg = cairo.RadialGradient(0, 0, 0, 0, 0, img.get_width() * scale * 0.45)
        sg.add_color_stop_rgba(0, 0, 0, 0, 0.35 * clamp(k)); sg.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.arc(0, 0, img.get_width() * scale * 0.45, 0, 2 * math.pi); c.set_source(sg); c.fill(); c.restore()
        cy += bobv
        c.save(); c.translate(cx, cy); c.rotate(math.sin(self.lt * 2.1) * 0.025); c.scale(scale, scale)
        c.translate(-img.get_width() / 2, -img.get_height() / 2)
        c.set_source_surface(img, 0, 0); c.paint_with_alpha(clamp(k * 1.4)); c.restore()

    def strike(self, x0, y0, x1, y1, t0, dur=0.35, col=RED, w=12):
        p = ease_out(prog(self.lt, t0, t0 + dur))
        if p <= 0: return
        c = self.c; c.set_source_rgb(*col); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x0, y0); c.line_to(x0 + (x1 - x0) * p, y0 + (y1 - y0) * p); c.stroke()


def rr(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); c.close_path()


def ground(c, field, t):
    bg, ink, _, _ = FIELDS[field]
    c.set_source_rgb(*bg); c.paint()
    # ledger ruling: horizontal hairlines + double margin rule, drifting slowly upward
    a = 0.10 if field == "green" else 0.13
    off = (t * 6) % 96
    c.set_source_rgba(*ink, a); c.set_line_width(2)
    y = 60 - off
    while y < H:
        c.move_to(0, y); c.line_to(W, y); y += 96
    c.stroke()
    c.set_source_rgba(*(GOLD if field == "green" else RED), 0.28); c.set_line_width(2)
    for x in (60, 70):
        c.move_to(x, 0); c.line_to(x, H)
    c.stroke()


def chrome(c, field, t, dur):
    bg, ink, ink2, accent = FIELDS[field]
    c.set_source_rgb(*GOLD); c.rectangle(0, 0, W, 14); c.fill()
    cx = Ctx(c, field, 0)
    cx.text("@dirhamdesk.ae", W / 2, 1530, NOTE + 6, accent, 1, align="c")
    c.set_source_rgba(*ink, 0.15); c.rectangle(LEFT, 1572, W - 2 * LEFT, 6); c.fill()
    c.set_source_rgb(*accent); c.rectangle(LEFT, 1572, (W - 2 * LEFT) * t / dur, 6); c.fill()


def render(scenes, out, stills=None):
    """scenes: list of (duration, field, draw_fn(ctx)). Hard cut between scenes whose field differs;
    content fades in over 0.25 s and out over the last 0.2 s within a scene."""
    starts = []; t = 0
    for d, f, fn in scenes:
        starts.append(t); t += d
    dur = t

    def frame(t):
        i = max(k for k, s in enumerate(starts) if s <= t + 1e-9)
        d, f, fn = scenes[i]; lt = t - starts[i]
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
        ground(c, f, t)
        z = 1 + 0.035 * (lt / d)
        c.save(); c.translate(W / 2, H * 0.42); c.scale(z, z); c.translate(-W / 2, -H * 0.42)
        c.push_group(); fn(Ctx(c, f, lt)); c.pop_group_to_source()
        nxt_same = i + 1 < len(scenes) and scenes[i + 1][1] == f
        fade_out = 1 - ease_out(prog(lt, d - 0.2, d)) if i + 1 < len(scenes) else 1
        c.paint_with_alpha(min(ease_out(prog(lt, 0, 0.25)) if i else 1.0, fade_out))
        c.restore()
        chrome(c, f, t, dur)
        buf = np.ndarray((H, W, 4), np.uint8, s.get_data())
        return np.ascontiguousarray(buf[..., [2, 1, 0]])

    if stills:
        from PIL import Image
        for tt in stills:
            Image.fromarray(frame(tt)).save(f"{out}_still_{tt}.jpg", quality=90)
        return dur, starts
    tmp = out + ".video.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                          "-maxrate", "6M", "-bufsize", "12M", "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp],
                         stdin=subprocess.PIPE)
    for k in range(int(dur * FPS)):
        p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()
    os.replace(tmp, out + ".video.mp4")
    return dur, starts


def sound(dur, starts, hits, ticks, out):
    SR = 44100; n = int(SR * dur); mix = np.zeros(n); rng = np.random.default_rng(2)
    def put(t0, sig):
        s = int(t0 * SR); m = min(len(sig), n - s)
        if m > 0 and s >= 0: mix[s:s + m] += sig[:m]
    for t in starts[1:]:
        L = int(0.45 * SR); tt = np.arange(L) / SR
        put(t - 0.22, 0.22 * np.convolve(rng.standard_normal(L), np.ones(10) / 10, "same") * np.sin(np.pi * tt / 0.45) ** 2)
    for t in hits:
        L = int(0.6 * SR); tt = np.arange(L) / SR
        put(t, 0.55 * np.sin(2 * np.pi * (45 + 60 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 6))
    for t in ticks:
        L = int(0.08 * SR); tt = np.arange(L) / SR
        put(t, 0.16 * np.sin(2 * np.pi * 1700 * tt) * np.exp(-tt * 60))
    mix = mix / max(1e-6, np.max(np.abs(mix))) * 0.7
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())


def finish(out, dur):
    subprocess.run(["python3", "/home/claude/music.py", str(dur), out + ".bed.wav"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out + ".video.mp4", "-i", out + ".bed.wav", "-i", out + ".sfx.wav",
                    "-filter_complex", "[1:a]volume=0.55[m];[2:a]volume=0.9[s];[m][s]amix=inputs=2:normalize=0[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out + ".tmp.mp4"], check=True)
    os.replace(out + ".tmp.mp4", out + ".mp4")
