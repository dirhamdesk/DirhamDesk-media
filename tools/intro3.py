"""Introducing Mr. Dirham (3D): office set, hop-in entrance, camera moves, speech bubbles, tagline end card."""
import sys, math, numpy as np, cairocffi as cairo, subprocess, os, wave
from PIL import Image
from ddcine import W, H, FPS, FONT, LEFT, GOLD, WHITE, MINT, rr, ease_out, back, prog, clamp, LABEL, NOTE, INK_DK
import intro as I
import intro2 as I2

DUR = 21.0
TEAL = (0.0, 0.47, 0.51)
LINES = [(3.1, 4.6, ["Hi! I'm Mr. Dirham."]),
         (5.2, 7.7, ["I make UAE tax simple", "for business owners."]),
         (8.4, 10.9, ["Corporate Tax. VAT.", "E-invoicing. Deadlines."]),
         (11.6, 14.0, ["My promise?", "Making your money make sense."]),
         (14.6, 16.8, ["Follow for", "1 UAE tax rule a day!"])]
IMG = cairo.ImageSurface.create_from_png("/home/claude/mrd3d/mr-dirham-3d-thumbs.png")
IW, IH = IMG.get_width(), IMG.get_height()
SC = 640 / IH
HOPS = [(0.0, 0.9, 1130, 900), (0.9, 1.8, 900, 700), (1.8, 2.7, 700, W / 2)]  # (t0, t1, x0, x1)


def mascot(c, t):
    feet = I2.FLOOR_Y + 10
    x, lift, sq = W / 2, 0.0, 0.0
    for t0, t1, x0, x1 in HOPS:
        if t0 <= t < t1:
            p = prog(t, t0, t1); x = x0 + (x1 - x0) * p; lift = math.sin(math.pi * p) * 170
            sq = 0.08 * math.sin(math.pi * p)
        if t1 <= t < t1 + 0.22:
            sq = -0.13 * math.sin(math.pi * prog(t, t1, t1 + 0.22))
    if t < HOPS[0][0]: x = HOPS[0][2]
    if t >= HOPS[-1][1]:
        x = W / 2
        sq += 0.012 * math.sin(t * 2.4)  # breathing
    talking = any(a <= t <= b for a, b, _ in LINES)
    tilt = (0.05 * math.sin(t * 3.0) if talking else 0.02 * math.sin(t * 1.3)) + (-0.08 if t < HOPS[-1][1] else 0)
    # shadow shrinks while in the air
    k = 1 - lift / 400
    c.save(); c.translate(x, feet + 4); c.scale(1, 0.13)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, IW * SC * 0.5 * k)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.45 * k); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.arc(0, 0, IW * SC * 0.5 * k, 0, 2 * math.pi); c.set_source(g); c.fill(); c.restore()
    c.save(); c.translate(x, feet - lift); c.rotate(tilt); c.scale(SC * (1 - sq * 0.6), SC * (1 + sq))
    c.translate(-IW / 2, -IH); c.set_source_surface(IMG, 0, 0); c.paint(); c.restore()


def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    z, fx, fy = I2.cam(t); drift = math.sin(t * 0.6) * 6
    c.save(); c.translate(W / 2, H * 0.47); c.scale(1 + (z - 1) * 0.5, 1 + (z - 1) * 0.5)
    c.translate(-W / 2 - (fx - 540) * 0.5 + drift, -H * 0.47 - (fy - 900) * 0.5)
    c.set_source_surface(I2.BG, -(I2.BW - W) / 2, -(I2.BH - H) / 2); c.paint(); c.restore()
    c.save(); c.translate(W / 2, H * 0.47); c.scale(z, z); c.translate(-fx + drift * 1.5, -fy)
    mascot(c, t); c.restore()
    for a, b, lines in LINES:
        I.bubble(c, lines, t, a, b, W / 2, 230)
    for name, t0, side, y in I.TOPICS:
        kk = back(prog(t, t0, t0 + 0.35)); out = 1 - ease_out(prog(t, 11.1, 11.4))
        if kk > 0 and out > 0:
            c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(LABEL)
            tw = c.text_extents(name)[4]; w = tw + 50; h = 64; x = W / 2 + side * 320 - w / 2
            c.save(); c.translate(x + w / 2, y + 420 + h / 2); c.scale(kk, kk); c.rotate(side * 0.05)
            rr(c, -w / 2, -h / 2, w, h, h / 2); c.set_source_rgba(*GOLD, out); c.fill()
            c.set_source_rgba(*INK_DK, out); c.move_to(-tw / 2, 13); c.show_text(name); c.restore()
    h0 = 1 - ease_out(prog(t, 2.6, 3.0))
    if h0 > 0:
        c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(LABEL); c.set_source_rgba(*MINT, h0); c.move_to(LEFT, 330); c.show_text("D I R H A M   D E S K")
        c.set_font_size(110); c.set_source_rgba(*WHITE, h0); c.move_to(LEFT, 470); c.show_text("Say hello")
        c.set_source_rgba(*GOLD, h0); c.move_to(LEFT, 590); c.show_text("to...")
    e = ease_out(prog(t, 17.2, 17.8))
    if e > 0:
        g = cairo.LinearGradient(0, 0, 0, 820); g.add_color_stop_rgba(0, 0, 0, 0, 0.6 * e); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.rectangle(0, 0, W, 820); c.set_source(g); c.fill()
        for i, (rx, ry, rs, rr_) in enumerate(I2.CONFETTI):
            tt = t - 17.2 - rr_ * 0.3
            if tt <= 0: continue
            x = rx * W + math.sin(tt * 3 + i) * 30; y = -60 + tt * (500 + ry * 500); spin = abs(math.cos(tt * (4 + rs * 6) + i))
            if x < W * 0.72 and y < 660: continue
            c.save(); c.translate(x, y); c.scale(max(0.15, spin), 1)
            c.arc(0, 0, 14 + rs * 10, 0, 2 * math.pi); c.set_source_rgb(0.91, 0.72, 0.29); c.fill_preserve()
            c.set_source_rgb(0.58, 0.33, 0.05); c.set_line_width(2.5); c.stroke(); c.restore()
        c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(LABEL); c.set_source_rgba(*MINT, e); c.move_to(LEFT, 300); c.show_text("M E E T")
        c.set_font_size(124); c.set_source_rgba(*GOLD, e); c.move_to(LEFT, 300 + 130 * e + 10); c.show_text("Mr. Dirham")
        c.set_font_size(48); c.set_source_rgba(*WHITE, e); c.move_to(LEFT, 540); c.show_text("Making Your Money")
        c.move_to(LEFT, 605); c.show_text("Make Sense.")
    c.set_source_rgb(*GOLD); c.rectangle(0, 0, W, 14); c.fill()
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(NOTE + 6)
    tw = c.text_extents("@dirhamdesk.ae")[4]; c.set_source_rgba(*GOLD, clamp((1.25 - z) / 0.1)); c.move_to(W / 2 - tw / 2, 1560); c.show_text("@dirhamdesk.ae")
    buf = np.ndarray((H, W, 4), np.uint8, s.get_data())
    return np.ascontiguousarray(buf[..., [2, 1, 0]])


def audio(out):
    SR = 44100; n = int(SR * DUR); mix = np.zeros(n); rng = np.random.default_rng(9)
    def put(t0, sig):
        s0 = int(t0 * SR); m = min(len(sig), n - s0)
        if m > 0: mix[s0:s0 + m] += sig[:m]
    for t0, t1, *_ in HOPS:  # hop whoosh + landing thud
        L = int(0.3 * SR); tt = np.arange(L) / SR
        put(t0, 0.15 * np.convolve(rng.standard_normal(L), np.ones(12) / 12, "same") * np.sin(np.pi * tt / 0.3))
        L = int(0.3 * SR); tt = np.arange(L) / SR
        put(t1, 0.5 * np.sin(2 * np.pi * (60 + 80 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 14))
    for a, b, _ in LINES:
        L = int(0.12 * SR); tt = np.arange(L) / SR
        put(a - 0.15, 0.25 * np.sin(2 * np.pi * (300 + 900 * tt / 0.12) * tt) * np.exp(-tt * 30))
    for t0 in [8.6, 9.0, 9.5, 10.0]:
        L = int(0.08 * SR); tt = np.arange(L) / SR; put(t0, 0.15 * np.sin(2 * np.pi * 1700 * tt) * np.exp(-tt * 60))
    L = int(0.6 * SR); tt = np.arange(L) / SR; put(17.2, 0.5 * np.sin(2 * np.pi * (45 + 60 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 6))
    for k in range(18):  # coin chimes
        L = int(0.25 * SR); tt = np.arange(L) / SR; f = 1800 + rng.integers(-300, 600)
        put(17.3 + k * 0.09, 0.06 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 18))
    mix = mix / np.max(np.abs(mix)) * 0.7
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())


OUT = "/home/claude/cine/intro3"
if __name__ == "__main__":
    if sys.argv[1:] == ["stills"]:
        for tt in [0.5, 2.95, 3.8, 6.5, 10.2, 12.8, 18.5]:
            Image.fromarray(frame(tt)).save(f"{OUT}_still_{tt}.jpg", quality=90)
        sys.exit()
    tmp = OUT + ".video.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-maxrate", "6M", "-bufsize", "12M",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for kf in range(int(DUR * FPS)):
        p.stdin.write(frame(kf / FPS).tobytes())
    p.stdin.close(); p.wait(); os.replace(tmp, OUT + ".video.mp4")
    audio(OUT + ".sfx.wav")
    from ddcine import finish
    finish(OUT, DUR)
