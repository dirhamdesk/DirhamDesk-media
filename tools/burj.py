"""Mr Dirham in Dubai: AI clip (Canva, v3 matte) + house-style overlays + green end card."""
import sys, math, subprocess, numpy as np, cairocffi as cairo
sys.path.insert(0, "/home/claude/cine")
from ddcine import (W, H, FPS, LEFT, DISP, TITLE, LABEL, NOTE, GOLD, WHITE, MINT, GREEN,
                    ease_out, prog, back, clamp, pose)

SRC = "/home/claude/mrdclip/v3.mp4"
CLIP = 10.125          # source length
CUT = 6.8              # shot change inside the AI clip
THUMBS = 7.35          # double thumbs up lands
END = 3.6              # end card length
TOTAL = CLIP + END
F = "Montserrat"


def font(c, size, bold=True):
    c.select_font_face(F, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)


def text(c, s, x, y, size, col, a=1.0, bold=True, align="l", track=0):
    font(c, size, bold)
    w = c.text_extents(s)[4] + track * (len(s) - 1)
    x0 = x - w / 2 if align == "c" else x
    c.set_source_rgba(*col, a)
    if track:
        for ch in s:
            c.move_to(x0, y); c.show_text(ch); x0 += c.text_extents(ch)[4] + track
    else:
        c.move_to(x0, y); c.show_text(s)
    return w


def slide(c, s, x, y, size, col, t, t0, bold=True, align="l", track=0, a=1.0, dur=0.45):
    """Line that slides up out of a mask. t0 < 0 means fully visible from frame 1."""
    p = 1.0 if t0 < 0 else ease_out(prog(t, t0, t0 + dur))
    if p <= 0: return
    c.save(); c.rectangle(0, y - size * 1.05, W, size * 1.35); c.clip()
    text(c, s, x, y + (1 - p) * size * 0.8, size, col, p * a, bold, align, track)
    c.restore()


def chrome(c, t):
    c.set_source_rgb(*GOLD); c.rectangle(0, 0, W, 16); c.fill()
    c.set_source_rgba(*GOLD, 0.9); c.rectangle(0, 16, W * clamp(t / TOTAL), 5); c.fill()


def panel(c, y0, y1, a):
    """Flat deep-green card with a gold rule on its left edge, for text over live footage."""
    c.set_source_rgba(*GREEN, 0.86 * a); c.rectangle(60, y0, W - 120, y1 - y0); c.fill()
    c.set_source_rgba(*GOLD, a); c.rectangle(60, y0, 8, y1 - y0); c.fill()


def overlay(c, t):
    # Act 1: hook, on screen from frame 1, leaves just before the shot change
    if t < CUT:
        a = 1 - prog(t, CUT - 0.35, CUT)
        panel(c, 240, 545, a)
        slide(c, "Mr. Dirham", LEFT + 20, 345, DISP, WHITE, t, -1, a=a)
        slide(c, "is in Dubai.", LEFT + 20, 450, DISP, GOLD, t, -1, a=a)
        slide(c, "1 UAE TAX RULE A DAY", LEFT + 22, 515, LABEL, MINT, t, 0.6, track=LABEL * 0.16, a=a)
    # Act 2: tagline lands with the double thumbs up
    if t >= THUMBS - 0.05:
        a = ease_out(prog(t, THUMBS - 0.05, THUMBS + 0.25))
        panel(c, 240, 530, a)
        slide(c, "Making Your Money", LEFT + 20, 328, TITLE, WHITE, t, THUMBS)
        slide(c, "Make Sense.", LEFT + 20, 436, DISP, GOLD, t, THUMBS + 0.18)
        slide(c, "@dirhamdesk.ae", LEFT + 22, 500, NOTE, MINT, t, THUMBS + 0.45)
    chrome(c, t)


MASCOT = None
SEND = ("Send this to a business", "owner in the UAE.")
def end_card(c, lt, t):
    global MASCOT
    c.set_source_rgb(*GREEN); c.paint()
    # ledger ground, drifting slowly
    off = (lt * 18) % 96
    c.set_line_width(2)
    for y in np.arange(-96 + off, H + 96, 96):
        c.set_source_rgba(1, 1, 1, 0.11); c.move_to(0, y); c.line_to(W, y); c.stroke()
    for x in (60, 70):
        c.set_source_rgba(*GOLD, 0.55); c.move_to(x, 0); c.line_to(x, H); c.stroke()
    slide(c, "Follow for", LEFT, 400, TITLE, WHITE, lt, 0.05)
    slide(c, "1 UAE tax rule", LEFT, 520, DISP, GOLD, lt, 0.2)
    slide(c, "a day.", LEFT, 630, DISP, GOLD, lt, 0.32)
    slide(c, SEND[0], LEFT, 740, LABEL, MINT, lt, 0.6, bold=False)
    slide(c, SEND[1], LEFT, 790, LABEL, MINT, lt, 0.7, bold=False)
    # Mr Dirham pops in, then bobs
    if MASCOT is None: MASCOT = pose("thumbs")
    p = back(prog(lt, 0.35, 0.85))
    if p > 0:
        h = 700 * p; s = h / MASCOT.get_height()
        bob = math.sin(lt * 3.2) * 10
        cx, base = W / 2 + 40, 1470 + bob
        c.save(); c.set_source_rgba(0, 0, 0, 0.22)
        c.scale(1, 0.18); c.arc(cx, (1475) / 0.18, 190 * p, 0, 2 * math.pi); c.fill(); c.restore()
        c.save(); c.translate(cx - MASCOT.get_width() * s / 2, base - h); c.scale(s, s)
        c.set_source_surface(MASCOT, 0, 0); c.paint(); c.restore()
    slide(c, "@dirhamdesk.ae", W / 2, 1560, LABEL, GOLD, lt, 0.9, align="c")
    chrome(c, t)


def frames_src():
    cmd = ["ffmpeg", "-v", "error", "-i", SRC, "-vf",
           f"fps={FPS},scale=1098:1920:flags=lanczos,crop={W}:{H}", "-f", "rawvideo", "-pix_fmt", "bgra", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = W * H * 4
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield bytearray(b)


def render(out, only=None):
    enc = None
    if only is None:
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                                "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                                "-maxrate", "6M", "-bufsize", "12M", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    i = 0
    for buf in frames_src():
        t = i / FPS
        arr = np.frombuffer(buf, np.uint8).reshape(H, W, 4); arr[..., 3] = 255
        s = cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, W, H, W * 4)
        overlay(cairo.Context(s), t)
        if only is None: enc.stdin.write(bytes(buf))
        elif i in only: s.write_to_png(f"/home/claude/mrdclip/still_{i}.png")
        i += 1
    n_end = int(END * FPS)
    for k in range(n_end):
        t = i / FPS
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        end_card(cairo.Context(s), k / FPS, t)
        if only is None: enc.stdin.write(bytes(s.get_data()))
        elif i in only: s.write_to_png(f"/home/claude/mrdclip/still_{i}.png")
        i += 1
    if enc: enc.stdin.close(); enc.wait()
    return i


if __name__ == "__main__":
    if sys.argv[1] == "stills":
        print(render(None, only={0, 90, int(7.9 * FPS), int(9.8 * FPS), int((CLIP + 2.0) * FPS)}))
    else:
        print(render(sys.argv[2]))
