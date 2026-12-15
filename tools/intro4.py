"""Introducing Mr. Dirham v4: puppet-rigged 3D mascot that walks in, gestures and celebrates."""
import sys, math, os, subprocess
sys.path.insert(0, "/home/claude/puppet")
import numpy as np
from PIL import Image
import puppet as P
import intro3 as I3
from ddcine import W, H, FPS, prog, clamp, ease_out

SC = 640 / P.IH
WALK = (0.0, 2.7, 1150, W / 2)


def mascot(c, t):
    feet = I3.I2.FLOOR_Y + 10
    t0, t1, x0, x1 = WALK
    la = ra = ll = rl = lift = sq = tilt = 0.0
    if t < t1:
        p = prog(t, t0, t1); x = x0 + (x1 - x0) * (p * 0.85 + ease_out(p) * 0.15)
        ph = t * 2 * math.pi * 1.7
        ll, rl = 0.30 * math.sin(ph), -0.30 * math.sin(ph)
        la, ra = 0.16 * math.sin(ph + math.pi), 0.16 * math.sin(ph + math.pi)
        lift = abs(math.sin(ph)) * 16; tilt = -0.05 + 0.02 * math.sin(ph * 2)
    else:
        x = W / 2
        sq = 0.012 * math.sin(t * 2.4)
        if t1 <= t < t1 + 0.25: sq = -0.10 * math.sin(math.pi * prog(t, t1, t1 + 0.25))  # stop settle
        talking = any(a <= t <= b for a, b, _ in I3.LINES)
        if talking:  # thumbs pump on the beat, sway
            beat = max(0.0, math.sin(t * 7.0)); beat2 = max(0.0, math.sin(t * 7.0 + math.pi))
            la, ra = 0.18 * beat, -0.18 * beat2
            tilt = 0.035 * math.sin(t * 3.0)
        # "Hi!" hop with arms up
        hp = prog(t, 3.05, 3.6)
        if 0 < hp < 1:
            lift = math.sin(math.pi * hp) * 120; sq = 0.07 * math.sin(math.pi * hp); la, ra = 0.45 * math.sin(math.pi * hp), -0.45 * math.sin(math.pi * hp)
        if 3.6 <= t < 3.85: sq = -0.12 * math.sin(math.pi * prog(t, 3.6, 3.85))
        # topics: arms open wide while tags pop
        op = clamp(min(prog(t, 8.3, 8.7), 1 - prog(t, 10.8, 11.2)))
        if op > 0: la, ra = la * (1 - op) + 0.42 * op, ra * (1 - op) - 0.42 * op
        # finale: celebration jumps
        if t >= 17.1:
            fp = ((t - 17.1) / 0.75) % 1.0
            lift = math.sin(math.pi * fp) * 140; sq = 0.07 * math.sin(math.pi * fp) - (0.1 if fp < 0.08 else 0)
            la, ra = 0.5 * math.sin(math.pi * fp) + 0.1, -0.5 * math.sin(math.pi * fp) - 0.1
            ll, rl = 0.12 * math.sin(math.pi * fp), -0.12 * math.sin(math.pi * fp)
    P.draw(c, x, feet, SC, la, ra, ll, rl, lift, sq, tilt)


I3.mascot = mascot
OUT = "/home/claude/cine/intro4"
if __name__ == "__main__":
    if sys.argv[1:] == ["stills"]:
        for tt in [0.4, 1.0, 3.3, 6.0, 9.5, 18.0]:
            Image.fromarray(I3.frame(tt)).save(f"{OUT}_still_{tt}.jpg", quality=90)
        sys.exit()
    tmp = OUT + ".video.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-maxrate", "6M", "-bufsize", "12M",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for kf in range(int(I3.DUR * FPS)):
        p.stdin.write(I3.frame(kf / FPS).tobytes())
    p.stdin.close(); p.wait(); os.replace(tmp, OUT + ".video.mp4")
    # footsteps instead of hop whooshes
    I3.HOPS = [(i * 0.294, i * 0.294 + 0.01, 0, 0) for i in range(9)]
    I3.audio(OUT + ".sfx.wav")
    from ddcine import finish
    finish(OUT, I3.DUR)
