"""Dirham Desk Reel: coming-soon app, Comment APP. House style v2."""
import sys, math
sys.path[:0] = ["/home/claude/puppet", "/home/claude/cine"]
import puppet as P
from ddcine import *
HOME = cairo.ImageSurface.create_from_png("/tmp/home.png"); ASK = cairo.ImageSurface.create_from_png("/tmp/askp.png")

def mr(x, mood, cx, feet, t0, h=430):
    lt = x.lt - t0; k = back(prog(lt, 0, 0.5))
    if k <= 0.01: return
    la = ra = lift = sq = tilt = 0.0
    if mood == "shock":
        j = math.exp(-max(lt, 0) * 3); la, ra = 0.4, -0.4; lift = 40 * j * abs(math.sin(lt * 12)); tilt = 0.04 * math.sin(lt * 9) * j; sq = 0.015 * math.sin(lt * 2.6)
    elif mood == "present":
        la = -0.05; ra = -0.6 + 0.08 * math.sin(lt * 4); tilt = 0.03 + 0.02 * math.sin(lt * 2.2); sq = 0.012 * math.sin(lt * 2.4)
    else:
        la, ra = 0.18 * max(0, math.sin(lt * 7)), -0.18 * max(0, math.sin(lt * 7 + math.pi)); hp = prog(lt, 0.6, 1.1)
        if 0 < hp < 1: lift = math.sin(math.pi * hp) * 90
        sq = 0.012 * math.sin(lt * 2.4)
    P.draw(x.c, cx, feet, h / P.IH * k, la, ra, 0, 0, lift, sq, tilt)

PX, PY, PW, PH = 430, 566, 530, 850
def phone(x, img, scroll, t0, ring=None):
    k = ease_out(prog(x.lt, t0, t0 + 0.5))
    if k <= 0: return
    c = x.c; c.save(); c.translate(0, (1 - k) * 260)
    rr(c, PX - 16, PY - 16, PW + 32, PH + 32, 62); c.set_source_rgba(0.03, 0.10, 0.08, k); c.fill()
    s = PW / 780; c.save(); rr(c, PX, PY, PW, PH, 48); c.clip(); c.translate(PX, PY - scroll * s); c.scale(s, s)
    c.set_source_surface(img, 0, 0); c.get_source().set_filter(cairo.FILTER_BEST); c.paint_with_alpha(k); c.restore()
    if ring:
        q = ease_out(prog(x.lt, ring[4], ring[4] + 0.4))
        if q > 0:
            rx, ry, rw, rh = ring[:4]; c.set_source_rgba(*GOLD, q); c.set_line_width(8); g = (1 - q) * 40
            rr(c, PX + rx * s - g, PY + (ry - scroll) * s - g, rw * s + 2 * g, rh * s + 2 * g, 18); c.stroke()
    c.restore()

def sheet(x, t0):
    """A bank statement drops into the phone."""
    p = prog(x.lt, t0, t0 + 0.9)
    if p >= 1 or x.lt < 0: return
    e = p * p * (3 - 2 * p); c = x.c; c.save(); c.translate(PX + PW / 2, 900 + e * 160); c.rotate(-0.08 * (1 - e)); z = 1.05 - 0.75 * e; c.scale(z, z)
    a = 1 - prog(p, 0.8, 1); rr(c, -260, -330, 520, 660, 14); c.set_source_rgba(1, 1, 1, a); c.fill()
    x.text("Bank statement", -215, -255, 40, INK_DK, a)
    rows = [("Customer payment", "+18,900"), ("Office rent", "-24,000"), ("Card sales", "+7,350"), ("Supplier transfer", "-62,400"), ("Salaries", "-71,200"), ("Fuel", "-230"), ("Customer payment", "+31,500")]
    for i, (n, v) in enumerate(rows):
        y = -175 + i * 68; x.text(n, -215, y, 27, (0.3, 0.4, 0.36), a, False); x.text(v, 215, y, 27, INK_DK, a, align="r")
        c.set_source_rgba(0.8, 0.86, 0.82, a); c.rectangle(-215, y + 20, 430, 2); c.fill()
    c.restore()

def s_hook(x):
    x.label("Check your balance", 430, -1)
    x.rich([("AED 6,840", x.accent)], LEFT, 610, 150, -1)
    x.rich([("in your bank", x.ink)], LEFT, 740, DISP, -1)
    x.rich([("isn't yours.", x.ink)], LEFT, 860, DISP, -1)
    x.line("Example: a small trading company", LEFT, 945, LABEL, -1, x.ink2, False)
    mr(x, "shock", 790, 1470, -1, 470)
def s_why(x):
    x.rich([("It's VAT.", x.accent)], LEFT, 560, 150, 0)
    x.rich([("Your customers", x.ink)], LEFT, 720, DISP - 6, 0.5)
    x.rich([("paid it to you.", x.ink)], LEFT, 836, DISP - 6, 0.62)
    x.rich([("It goes to the FTA.", x.ink)], LEFT, 952, DISP - 6, 1.3)
    mr(x, "present", 300, 1470, 0.3, 430)
def s_app(x):
    if x.lt < 2.0: x.rich([("Drop in your", x.ink)], LEFT, 380, DISP - 8, 0); x.rich([("bank statement.", x.ink)], LEFT, 500, DISP - 8, 0.12)
    else: x.rich([("See what to", x.ink)], LEFT, 380, DISP - 8, 2.0); x.rich([("keep for tax.", x.accent)], LEFT, 500, DISP - 8, 2.12)
    q = prog(x.lt, 1.6, 3.1); q = q * q * (3 - 2 * q)
    phone(x, HOME, q * 2130, 0, (70, 2944, 640, 92, 3.2)); sheet(x, 0.35)
    mr(x, "present", 212, 1480, 0.5, 350)
def s_ask(x):
    x.rich([("Not sure?", x.ink)], LEFT, 380, DISP - 8, 0); x.rich([("Ask Mr. Dirham.", x.accent)], LEFT, 500, DISP - 8, 0.15)
    phone(x, ASK, 200 * ease_out(prog(x.lt, 0.7, 1.4)), 0, (30, 938, 634, 346, 1.5))
    mr(x, "thumbs", 212, 1480, 0.4, 350)
def s_cta(x):
    x.label("The app is coming soon", 430, 0)
    x.rich([("Comment", x.ink)], LEFT, 570, DISP + 6, 0.12)
    x.rich([("APP", x.accent)], LEFT, 770, FIG, 0.3)
    x.line("and I'll send you early access.", LEFT, 870, TITLE - 18, 0.6, x.ink2, False)
    mr(x, "thumbs", 760, 1470, 0.5, 520)

scenes = [(2.6, "green", s_hook), (3.4, "cream", s_why), (5.8, "green", s_app), (3.8, "green", s_ask), (3.6, "green", s_cta)]
OUT = "/home/claude/cine/app"
if __name__ == "__main__":
    if sys.argv[1:] == ["stills"]: render(scenes, OUT, stills=[0.0, 4.9, 6.9, 10.9, 14.6, 18.2]); sys.exit()
    dur, st = render(scenes, OUT)
    sound(dur, st, [st[1] + .1, st[2] + 3.25, st[4] + .35], [st[2] + 1.2, st[3] + 1.5], OUT + ".sfx.wav"); finish(OUT, dur)
