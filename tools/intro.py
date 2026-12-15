"""Meet Mr D: intro Reel. Walk in, blink, talk (speech bubbles + blip voice), gestures."""
import sys, math, numpy as np, cairocffi as cairo, subprocess, os, wave
from ddcine import W, H, FPS, FONT, LEFT, GOLD, WHITE, MINT, ground, chrome, rr, ease_out, back, prog, clamp, LABEL, NOTE, INK_DK
import mrd_anim as M

DUR = 21.0
# (start, end, text, gesture, expr)
LINES = [(3.1, 4.6, ["Hi! I'm Mr D."], "wave", "happy"),
         (5.2, 7.7, ["I turn UAE tax rules", "into 30-second answers."], "point", "happy"),
         (8.4, 10.9, ["Corporate Tax. VAT.", "E-invoicing. Deadlines."], "calc", "happy"),
         (11.6, 14.0, ["No jargon.", "No scary surprises."], "think", "happy"),
         (14.6, 16.8, ["Follow me for", "1 UAE tax rule a day!"], "thumbs", "happy")]
GEST_TL = [(0.0, "rest"), (2.9, "wave"), (5.0, "point"), (8.2, "calc"), (11.4, "think"), (14.4, "thumbs"), (18.6, "wave")]
BLINKS = [1.6, 4.9, 7.9, 10.6, 13.2, 16.9, 19.4]
WALK_END = 2.8
TOPICS = [("CORPORATE TAX", 8.6, -1, 470), ("VAT", 9.0, 1, 470), ("E-INVOICING", 9.5, -1, 600), ("DEADLINES", 10.0, 1, 600)]


def talking(t):
    for a, b, *_ in LINES:
        if a <= t <= b:
            syl = abs(math.sin((t - a) * 13.0)) * (0.55 + 0.45 * abs(math.sin((t - a) * 3.1)))
            return syl
    return 0.0


def gesture(t):
    prev, cur, ts = "rest", "rest", 0.0
    for s, g in GEST_TL:
        if t >= s: prev, cur, ts = cur, g, s
    return prev, cur, ease_out(prog(t, ts, ts + 0.35))


def bubble(c, lines, t, a, b, cx, top):
    k = back(prog(t, a - 0.15, a + 0.2)); out = 1 - ease_out(prog(t, b + 0.25, b + 0.5))
    if k <= 0 or out <= 0: return
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); size = 58; c.set_font_size(size)
    wmax = max(c.text_extents(l)[4] for l in lines); bw = wmax + 90; bh = len(lines) * size * 1.25 + 70
    c.save(); c.translate(cx, top + bh); c.scale(k, k); c.translate(-cx, -(top + bh))
    x0 = cx - bw / 2
    rr(c, x0 + 8, top + 10, bw, bh, 40); c.set_source_rgba(0, 0, 0, 0.25 * out); c.fill()
    rr(c, x0, top, bw, bh, 40); c.set_source_rgba(1, 1, 1, out); c.fill()
    c.move_to(cx - 30, top + bh - 2); c.line_to(cx + 10, top + bh + 60); c.line_to(cx + 40, top + bh - 2); c.close_path(); c.fill()
    # words appear as they are "spoken"
    total = sum(len(l) for l in lines); shown = total * clamp((t - a) / max(0.4, (b - a) * 0.8)); n = 0
    for i, l in enumerate(lines):
        y = top + 55 + size * 0.85 + i * size * 1.25
        x = cx - c.text_extents(l)[4] / 2
        for ch in l:
            c.set_source_rgba(*INK_DK, out * (1.0 if n < shown else 0.12)); c.move_to(x, y); c.show_text(ch)
            x += c.text_extents(ch)[4]; n += 1
    c.restore()


def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    ground(c, "green", t)
    R = 190; cy = 1040
    if t < WALK_END:
        p = ease_out(prog(t, 0, WALK_END)) * 0.15 + prog(t, 0, WALK_END) * 0.85
        cx = 60 + (W / 2 - 60) * p; phase = t * 2 * math.pi * 1.6
    else:
        cx = W / 2; phase = None
    g0, g1, k = gesture(t)
    arms = M.arms_for(g0, g1, k, t, phase)
    bl = 0.0
    for b0 in BLINKS:
        if b0 <= t <= b0 + 0.18: bl = 1 - abs((t - b0) / 0.09 - 1)
    look = (0.4 * math.sin(t * 0.7), -0.8 if any(a - 0.2 <= t <= b for a, b, *_ in LINES) else 0.2)
    M.draw(c, cx, cy, R, t, arms, phase, clamp(bl), talking(t), "happy", look, calc=(g1 == "calc" and k > 0.5))
    for a, b, lines, *_ in LINES:
        bubble(c, lines, t, a, b, W / 2, 300)
    for name, t0, side, y in TOPICS:
        kk = back(prog(t, t0, t0 + 0.35)); out = 1 - ease_out(prog(t, 11.1, 11.4))
        if kk > 0 and out > 0:
            c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(LABEL)
            tw = c.text_extents(name)[4]; w = tw + 50; h = 64
            x = W / 2 + side * 320 - w / 2
            c.save(); c.translate(x + w / 2, y + 380 + h / 2); c.scale(kk, kk)
            rr(c, -w / 2, -h / 2, w, h, h / 2); c.set_source_rgba(*GOLD, out); c.fill()
            c.set_source_rgba(*INK_DK, out); c.move_to(-tw / 2, 13); c.show_text(name); c.restore()
    h0 = 1 - ease_out(prog(t, 2.6, 3.0))
    if h0 > 0:
        c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(LABEL); c.set_source_rgba(*MINT, h0); c.move_to(LEFT, 420); c.show_text("D I R H A M   D E S K")
        c.set_font_size(110); c.set_source_rgba(*WHITE, h0); c.move_to(LEFT, 560); c.show_text("Who's")
        c.set_source_rgba(*GOLD, h0); c.move_to(LEFT, 680); c.show_text("this?")
    # end title
    e = ease_out(prog(t, 17.2, 17.8))
    if e > 0:
        c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(LABEL); c.set_source_rgba(*MINT, e); c.move_to(LEFT, 400); c.show_text("M E E T")
        c.set_font_size(150); c.set_source_rgba(*GOLD, e); c.move_to(LEFT, 400 + 150 * e + 10 * (1 - e)); c.show_text("Mr D")
        c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(NOTE + 6)
        c.set_source_rgba(*WHITE, e); c.move_to(LEFT, 640); c.show_text("Your UAE tax guide at Dirham Desk")
    chrome(c, "green", t, DUR)
    buf = np.ndarray((H, W, 4), np.uint8, s.get_data())
    return np.ascontiguousarray(buf[..., [2, 1, 0]])


def audio(out):
    SR = 44100; n = int(SR * DUR); mix = np.zeros(n); rng = np.random.default_rng(5)
    def put(t0, sig):
        s0 = int(t0 * SR); m = min(len(sig), n - s0)
        if m > 0: mix[s0:s0 + m] += sig[:m]
    # footsteps
    st = 0.15
    while st < WALK_END:
        L = int(0.06 * SR); tt = np.arange(L) / SR
        put(st, 0.25 * np.convolve(rng.standard_normal(L), np.ones(30) / 30, "same") * np.exp(-tt * 60)); st += 1 / 3.2
    # blip voice per syllable while talking
    for a, b, *_ in LINES:
        tt0 = a
        while tt0 < b:
            f = 520 + rng.integers(-90, 140); L = int(0.07 * SR); tt = np.arange(L) / SR
            put(tt0, 0.18 * np.sin(2 * np.pi * f * tt) * np.sin(np.pi * tt / 0.07)); tt0 += 1 / 7.5 + rng.random() * 0.03
        L = int(0.12 * SR); tt = np.arange(L) / SR  # bubble pop
        put(a - 0.15, 0.25 * np.sin(2 * np.pi * (300 + 900 * tt / 0.12) * tt) * np.exp(-tt * 30))
    for t0 in [8.6, 9.0, 9.5, 10.0]:
        L = int(0.08 * SR); tt = np.arange(L) / SR; put(t0, 0.15 * np.sin(2 * np.pi * 1700 * tt) * np.exp(-tt * 60))
    L = int(0.6 * SR); tt = np.arange(L) / SR; put(17.2, 0.5 * np.sin(2 * np.pi * (45 + 60 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 6))
    mix = mix / np.max(np.abs(mix)) * 0.7
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())


OUT = "/home/claude/cine/intro"
if __name__ == "__main__":
    if sys.argv[1:] == ["stills"]:
        from PIL import Image
        for tt in [1.2, 3.8, 6.5, 10.2, 12.8, 18.5]:
            Image.fromarray(frame(tt)).save(f"{OUT}_still_{tt}.jpg", quality=90)
        sys.exit()
    tmp = OUT + ".video.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-maxrate", "6M", "-bufsize", "12M",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)):
        p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait(); os.replace(tmp, OUT + ".video.mp4")
    audio(OUT + ".sfx.wav")
    from ddcine import finish
    finish(OUT, DUR)
