"""Meet Mr D v2: office set with Dubai skyline (depth of field), camera moves, squash & stretch, jump, lean, confetti."""
import sys, math, numpy as np, cairocffi as cairo, subprocess, os
from PIL import Image, ImageFilter
from ddcine import W, H, FPS, FONT, LEFT, GOLD, WHITE, MINT, rr, ease_out, back, prog, clamp, LABEL, NOTE, INK_DK
import mrd_anim as M
import intro as I  # reuse LINES, GEST_TL, BLINKS, TOPICS, talking(), bubble(), audio()

DUR = I.DUR
FLOOR_Y = 1335  # feet line in world coords
BW, BH = 1500, 2400  # background canvas (bigger than frame for camera moves)


def build_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, BW, BH); c = cairo.Context(s)
    # wall
    g = cairo.LinearGradient(0, 0, 0, BH); g.add_color_stop_rgb(0, 0.05, 0.22, 0.17); g.add_color_stop_rgb(1, 0.03, 0.14, 0.11)
    c.set_source(g); c.paint()
    # window with dusk sky + skyline
    wx, wy, ww, wh = 170, 260, 1160, 980
    sky = cairo.LinearGradient(0, wy, 0, wy + wh)
    sky.add_color_stop_rgb(0, 0.10, 0.20, 0.30); sky.add_color_stop_rgb(0.55, 0.55, 0.38, 0.30); sky.add_color_stop_rgb(1, 0.93, 0.66, 0.30)
    c.rectangle(wx, wy, ww, wh); c.set_source(sky); c.fill()
    sun = cairo.RadialGradient(wx + ww * 0.7, wy + wh * 0.82, 0, wx + ww * 0.7, wy + wh * 0.82, 380)
    sun.add_color_stop_rgba(0, 1, 0.85, 0.5, 0.9); sun.add_color_stop_rgba(1, 1, 0.85, 0.5, 0)
    c.save(); c.rectangle(wx, wy, ww, wh); c.clip(); c.set_source(sun); c.paint()
    rng = np.random.default_rng(4); base = wy + wh
    for layer, (col, hmin, hmax) in enumerate([((0.30, 0.25, 0.28), 120, 320), ((0.12, 0.13, 0.17), 160, 480)]):
        x = wx - 20
        while x < wx + ww:
            bw = rng.integers(50, 120); bh = rng.integers(hmin, hmax)
            c.rectangle(x, base - bh, bw, bh); c.set_source_rgb(*col); c.fill()
            if layer == 1:
                for yy in range(int(base - bh + 20), int(base) - 10, 34):
                    for xx in range(int(x) + 10, int(x + bw) - 10, 22):
                        if rng.random() < 0.35:
                            c.rectangle(xx, yy, 8, 12); c.set_source_rgba(1, 0.82, 0.45, 0.8); c.fill()
            x += bw + rng.integers(4, 30)
    # tall tower silhouette (generic stepped spire)
    tx = wx + ww * 0.36
    pts = [(-70, 0), (-70, -420), (-45, -420), (-45, -600), (-25, -600), (-25, -760), (-8, -760), (0, -930), (8, -760), (25, -760),
           (25, -560), (45, -560), (45, -380), (70, -380), (70, 0)]
    c.move_to(tx + pts[0][0], base + pts[0][1])
    for px, py in pts[1:]: c.line_to(tx + px, base + py)
    c.close_path(); c.set_source_rgb(0.10, 0.11, 0.15); c.fill()
    c.restore()
    # window frame + mullions
    c.set_source_rgb(0.02, 0.10, 0.08); c.set_line_width(26); c.rectangle(wx, wy, ww, wh); c.stroke()
    c.set_line_width(14)
    for k in (1, 2): c.move_to(wx + ww * k / 3, wy); c.line_to(wx + ww * k / 3, wy + wh)
    c.move_to(wx, wy + wh * 0.45); c.line_to(wx + ww, wy + wh * 0.45); c.stroke()
    # light from window spilling on wall
    spill = cairo.RadialGradient(wx + ww / 2, wy + wh, 50, wx + ww / 2, wy + wh, 900)
    spill.add_color_stop_rgba(0, 1, 0.8, 0.45, 0.18); spill.add_color_stop_rgba(1, 1, 0.8, 0.45, 0)
    c.set_source(spill); c.paint()
    # floor
    fy = FLOOR_Y + 40 + (BH - H) // 2
    fg = cairo.LinearGradient(0, fy, 0, BH); fg.add_color_stop_rgb(0, 0.09, 0.27, 0.21); fg.add_color_stop_rgb(1, 0.03, 0.12, 0.09)
    c.rectangle(0, fy, BW, BH - fy); c.set_source(fg); c.fill()
    c.set_source_rgba(1, 1, 1, 0.06); c.set_line_width(2)
    vx = BW / 2
    for k in range(-12, 13):
        c.move_to(vx + k * 60, fy); c.line_to(vx + k * 420, BH)
    yy, step = fy, 30
    while yy < BH:
        c.move_to(0, yy); c.line_to(BW, yy); yy += step; step *= 1.25
    c.stroke()
    # warm reflection of window on floor
    rf = cairo.LinearGradient(0, fy, 0, fy + 500); rf.add_color_stop_rgba(0, 1, 0.75, 0.4, 0.22); rf.add_color_stop_rgba(1, 1, 0.75, 0.4, 0)
    c.rectangle(wx + 100, fy, ww - 200, 500); c.set_source(rf); c.fill()
    # skirting
    c.rectangle(0, fy - 8, BW, 16); c.set_source_rgb(0.02, 0.08, 0.06); c.fill()
    s.write_to_png("/tmp/bg_sharp.png")
    im = Image.open("/tmp/bg_sharp.png").filter(ImageFilter.GaussianBlur(7))
    im.save("/tmp/bg_blur.png")
    return cairo.ImageSurface.create_from_png("/tmp/bg_blur.png")


BG = build_bg()

# camera keyframes: (time, zoom, focus_x, focus_y) in world coords; eased between
CAM = [(0.0, 1.0, 540, 900), (2.6, 1.0, 540, 900), (3.0, 1.45, 540, 860), (4.7, 1.45, 540, 860), (5.1, 1.12, 540, 880),
       (7.8, 1.12, 540, 880), (8.3, 1.0, 540, 900), (11.0, 1.0, 540, 900), (11.4, 1.5, 540, 860), (14.1, 1.5, 540, 860),
       (14.5, 1.18, 540, 880), (16.9, 1.18, 540, 880), (17.3, 1.0, 540, 900), (DUR, 1.06, 540, 900)]


def cam(t):
    for (t0, z0, x0, y0), (t1, z1, x1, y1) in zip(CAM, CAM[1:]):
        if t0 <= t <= t1:
            k = 0.5 - 0.5 * math.cos(math.pi * prog(t, t0, t1)) if t1 - t0 < 0.6 else prog(t, t0, t1)
            return z0 + (z1 - z0) * k, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
    return CAM[-1][1:]


CONFETTI = [(np.random.default_rng(i).random(4)) for i in range(60)]


def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    z, fx, fy = cam(t)
    drift = math.sin(t * 0.6) * 6
    # background with parallax (moves half as much)
    c.save(); c.translate(W / 2, H * 0.47); c.scale(1 + (z - 1) * 0.5, 1 + (z - 1) * 0.5)
    c.translate(-W / 2 - (fx - 540) * 0.5 + drift, -H * 0.47 - (fy - 900) * 0.5)
    c.set_source_surface(BG, -(BW - W) / 2, -(BH - H) / 2); c.paint(); c.restore()
    # world
    c.save(); c.translate(W / 2, H * 0.47); c.scale(z, z); c.translate(-fx + drift * 1.5, -fy + (900 - H * 0.47) * 0 - (H * 0.47 - 900))
    R = 190; cy = FLOOR_Y - 1.42 * R
    if t < I.WALK_END:
        p = ease_out(prog(t, 0, I.WALK_END)) * 0.15 + prog(t, 0, I.WALK_END) * 0.85
        cx = 60 + (W / 2 - 60) * p; phase = t * 2 * math.pi * 1.6
    else:
        cx = W / 2; phase = None
    # jump on "Hi!"
    jt = prog(t, 3.0, 3.55); jump = math.sin(math.pi * jt) * 0.55 * R if 0 < jt < 1 else 0
    # squash & stretch
    sq = 0.0
    if phase is not None: sq = -0.05 * max(0, math.cos(phase * 2))
    if 2.75 < t < 3.0: sq = -0.12 * math.sin(math.pi * prog(t, 2.75, 3.0))     # anticipation
    if 0 < jt < 1: sq = 0.10 * math.sin(math.pi * jt)                          # stretch in air
    if 3.55 < t < 3.85: sq = -0.14 * math.sin(math.pi * prog(t, 3.55, 3.85))   # landing squash
    tk = I.talking(t)
    lean = 0.05 * math.sin(t * 2.3) * (1 if tk > 0 else 0.3) + (0.04 if phase is not None else 0)
    g0, g1, k = I.gesture(t)
    k = back(prog(t, next(s0 for s0, g in reversed(I.GEST_TL) if s0 <= t), next(s0 for s0, g in reversed(I.GEST_TL) if s0 <= t) + 0.4), 1.8)
    arms = M.arms_for(g0, g1, clamp(k) if k < 1 else 1 + (k - 1) * 0.6, t, phase)
    bl = 0.0
    for b0 in I.BLINKS:
        if b0 <= t <= b0 + 0.18: bl = 1 - abs((t - b0) / 0.09 - 1)
    look = (0.4 * math.sin(t * 0.7), -0.8 if any(a - 0.2 <= t <= b for a, b, *_ in I.LINES) else 0.2)
    brow = 1.0 if any(abs(t - a) < 0.35 for a, *_ in I.LINES) else 0.0
    feet = FLOOR_Y + 0.08 * R
    c.save(); c.translate(cx, feet - jump); c.rotate(lean); c.scale(1 - sq * 0.6, 1 + sq); c.translate(-cx, -feet)
    M.draw(c, cx, cy, R, t, arms, phase, clamp(bl), tk, "happy", look, calc=(g1 == "calc" and k > 0.5), brow_up=brow)
    c.restore()
    c.restore()
    # overlay UI (not affected by camera)
    for a, b, lines, *_ in I.LINES:
        I.bubble(c, lines, t, a, b, W / 2, 230)
    for name, t0, side, y in I.TOPICS:
        kk = back(prog(t, t0, t0 + 0.35)); out = 1 - ease_out(prog(t, 11.1, 11.4))
        if kk > 0 and out > 0:
            c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(LABEL)
            tw = c.text_extents(name)[4]; w = tw + 50; h = 64
            x = W / 2 + side * 320 - w / 2
            c.save(); c.translate(x + w / 2, y + 420 + h / 2); c.scale(kk, kk); c.rotate(side * 0.05)
            rr(c, -w / 2, -h / 2, w, h, h / 2); c.set_source_rgba(*GOLD, out); c.fill()
            c.set_source_rgba(*INK_DK, out); c.move_to(-tw / 2, 13); c.show_text(name); c.restore()
    h0 = 1 - ease_out(prog(t, 2.6, 3.0))
    if h0 > 0:
        c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(LABEL); c.set_source_rgba(*MINT, h0); c.move_to(LEFT, 330); c.show_text("D I R H A M   D E S K")
        c.set_font_size(110); c.set_source_rgba(*WHITE, h0); c.move_to(LEFT, 470); c.show_text("Who's")
        c.set_source_rgba(*GOLD, h0); c.move_to(LEFT, 590); c.show_text("this?")
    e = ease_out(prog(t, 17.2, 17.8))
    if e > 0:
        # darken top for legibility
        g = cairo.LinearGradient(0, 0, 0, 800); g.add_color_stop_rgba(0, 0, 0, 0, 0.55 * e); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.rectangle(0, 0, W, 800); c.set_source(g); c.fill()
        # coin confetti
        for i, (rx, ry, rs, rr_) in enumerate(CONFETTI):
            tt = t - 17.2 - rr_ * 0.3
            if tt <= 0: continue
            x = rx * W + math.sin(tt * 3 + i) * 30; y = -60 + tt * (500 + ry * 500); spin = abs(math.cos(tt * (4 + rs * 6) + i))
            c.save(); c.translate(x, y); c.scale(max(0.15, spin), 1)
            c.arc(0, 0, 14 + rs * 10, 0, 2 * math.pi); c.set_source_rgb(0.85 + 0.1 * rs, 0.68, 0.18); c.fill_preserve()
            c.set_source_rgb(0.45, 0.33, 0.04); c.set_line_width(2.5); c.stroke(); c.restore()
        c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(LABEL); c.set_source_rgba(*MINT, e); c.move_to(LEFT, 330); c.show_text("M E E T")
        c.set_font_size(150); c.set_source_rgba(*GOLD, e); c.move_to(LEFT, 330 + 150 * e + 10); c.show_text("Mr D")
        c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(NOTE + 6)
        c.set_source_rgba(*WHITE, e); c.move_to(LEFT, 570); c.show_text("Your UAE tax guide at Dirham Desk")
    # chrome
    c.set_source_rgb(*GOLD); c.rectangle(0, 0, W, 14); c.fill()
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(NOTE + 6)
    tw = c.text_extents("@dirhamdesk.ae")[4]; c.set_source_rgba(*GOLD, clamp((1.25 - z) / 0.1)); c.move_to(W / 2 - tw / 2, 1560); c.show_text("@dirhamdesk.ae")
    buf = np.ndarray((H, W, 4), np.uint8, s.get_data())
    return np.ascontiguousarray(buf[..., [2, 1, 0]])


OUT = "/home/claude/cine/intro2"
if __name__ == "__main__":
    if sys.argv[1:] == ["stills"]:
        for tt in [0.0, 3.3, 4.0, 6.5, 10.2, 12.8, 18.4]:
            Image.fromarray(frame(tt)).save(f"{OUT}_still_{tt}.jpg", quality=90)
        sys.exit()
    tmp = OUT + ".video.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-maxrate", "6M", "-bufsize", "12M",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for kf in range(int(DUR * FPS)):
        p.stdin.write(frame(kf / FPS).tobytes())
    p.stdin.close(); p.wait(); os.replace(tmp, OUT + ".video.mp4")
    I.audio(OUT + ".sfx.wav")
    from ddcine import finish
    finish(OUT, DUR)
