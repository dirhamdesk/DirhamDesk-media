"""Mr Dirham CT registration walk-and-talk: 3 Canva scenes + captions timed to speech + end card."""
import sys, subprocess, numpy as np, cairocffi as cairo
sys.path.insert(0, "/home/claude/cine")
import burj
from burj import slide, panel, end_card, text
from ddcine import W, H, FPS, LEFT, DISP, TITLE, LABEL, NOTE, GOLD, WHITE, MINT, GREEN, ease_out, prog

import os
D = os.environ.get("CTDIR", "/home/claude/ct/")
SCENES = [D + "s1.mp4", D + "s2.mp4", D + "s3.mp4"]
SL = 12.25
END = 3.4
TOTAL = SL * 3 + END
burj.TOTAL = TOTAL
burj.SEND = ("Send this to someone who", "just got their licence.")

TOP, BOT = (240, 570), (1290, 1595)

# captions: (scene, start, end, where, [(text, size, colour, rel_y, delay)])
CAPS = [
    (0, -1, 3.2, TOP, [("Just got your", DISP, WHITE, 105, -1), ("UAE licence?", DISP, GOLD, 210, -1)]),
    (0, 3.25, 6.8, TOP, [("Your Corporate Tax", TITLE, WHITE, 100, 0), ("clock just started.", TITLE, GOLD, 190, 0.9)]),
    (0, 6.85, 12.25, TOP, [("3 MONTHS", DISP, GOLD, 115, 0), ("to register.", TITLE, WHITE, 215, 0.6)]),
    (1, 0.0, 3.0, TOP, [("No profit yet?", DISP, WHITE, 115, 0), ("Still register.", TITLE, GOLD, 215, 1.7)]),
    (1, 3.05, 6.1, TOP, [("Free zone?", DISP, WHITE, 115, 0), ("Yep, still register.", TITLE, GOLD, 215, 1.75)]),
    (1, 6.15, 12.25, TOP, [("AED 10,000", DISP, GOLD, 115, 0), ("fine if you miss it.", TITLE, WHITE, 215, 0.6)]),
    (2, 0.1, 2.9, TOP, [("Honestly?", DISP, WHITE, 115, 0), ("It's easy.", DISP, GOLD, 225, 1.65)]),
    (2, 2.95, 6.5, TOP, [("Online on EmaraTax", TITLE, WHITE, 100, 0), ("about 25 minutes.", TITLE, GOLD, 190, 1.9)]),
    (2, 6.6, 9.0, BOT, [("Don't wait for", DISP, WHITE, 115, 0), ("month 3.", DISP, GOLD, 225, 0.9)]),
]


def overlay(c, scene, lt, t):
    for sc, a, b, (y0, y1), lines in CAPS:
        if sc != scene or not ((a if a >= 0 else 0) <= lt < b): continue
        start = 0 if a < 0 else a
        alpha = (1.0 if a < 0 else ease_out(prog(lt, start, start + 0.2))) * (1 - prog(lt, b - 0.18, b))
        panel(c, y0, y1, alpha)
        for s, size, col, ry, dl in lines:
            t0 = -1 if (a < 0 and dl < 0) else start + max(dl, 0)
            slide(c, s, LEFT + 20, y0 + ry, size, col, lt, t0, a=alpha)
        if (y0, y1) == TOP:
            slide(c, "@dirhamdesk.ae", LEFT + 22, y1 - 26, NOTE, MINT, lt, -1, a=alpha * 0.9)
    burj.chrome(c, t)


def frames(path):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf",
                          f"fps={FPS},scale=1098:1920:flags=lanczos,crop={W}:{H}", "-f", "rawvideo",
                          "-pix_fmt", "bgra", "-"], stdout=subprocess.PIPE)
    n = W * H * 4
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield bytearray(b)


def render(out=None, only=None):
    enc = None
    if out:
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                                "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                                "-maxrate", "6M", "-bufsize", "12M", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    i = 0
    for sc, path in enumerate(SCENES):
        k = 0
        for buf in frames(path):
            if k >= int(SL * FPS): break
            lt, t = k / FPS, i / FPS
            np.frombuffer(buf, np.uint8).reshape(H, W, 4)[..., 3] = 255
            s = cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, W, H, W * 4)
            overlay(cairo.Context(s), sc, lt, t)
            if enc: enc.stdin.write(bytes(buf))
            elif i in only: s.write_to_png(f"{D}st_{i:04d}.png")
            i += 1; k += 1
    for k in range(int(END * FPS)):
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        end_card(cairo.Context(s), k / FPS, i / FPS)
        if enc: enc.stdin.write(bytes(s.get_data()))
        elif i in only: s.write_to_png(f"{D}st_{i:04d}.png")
        i += 1
    if enc: enc.stdin.close(); enc.wait()
    return i


if __name__ == "__main__":
    if sys.argv[1] == "stills":
        ts = [0.2, 4.5, 8.5, 12.25 + 2.2, 12.25 + 4.9, 12.25 + 8, 24.5 + 2, 24.5 + 5.2, 24.5 + 7.5, 24.5 + 10.5, 38]
        print(render(None, {int(x * FPS) for x in ts}))
    else:
        print(render(sys.argv[2]))
