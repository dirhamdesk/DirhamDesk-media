"""Dirham Desk Reel: 5 checks + Comment CHECKLIST (lead magnet). House style v2."""
import sys, os, math
sys.path.insert(0, "/home/claude/puppet")
import puppet as P
from ddcine import *

MR_H = 470  # on-screen height of the 3D Mr Dirham, px


def mr_dirham(x, mood, cx, feet_y, t0):
    """Real 3D Mr Dirham (puppet rig): pops up, then reacts. mood: shock | present | thumbs."""
    lt = x.lt - t0
    k = back(prog(lt, 0, 0.5))
    if k <= 0.01: return
    sc = MR_H / P.IH * k
    la = ra = ll = rl = lift = sq = tilt = 0.0
    if mood == "shock":  # arms flung out, small jolt
        j = math.exp(-max(lt, 0) * 3.0)
        la, ra = 0.4, -0.4
        lift = 40 * j * abs(math.sin(lt * 12)); tilt = 0.04 * math.sin(lt * 9) * j
        sq = 0.015 * math.sin(lt * 2.6)
    elif mood == "present":  # right arm raised toward the text, gentle sway
        la = 0.7 + 0.08 * math.sin(lt * 4.0); ra = -0.05
        tilt = -0.03 + 0.02 * math.sin(lt * 2.2); sq = 0.012 * math.sin(lt * 2.4)
    else:  # thumbs: pump on the beat, small hop
        b1 = max(0.0, math.sin(lt * 7.0)); b2 = max(0.0, math.sin(lt * 7.0 + math.pi))
        la, ra = 0.18 * b1, -0.18 * b2
        hp = prog(lt, 0.6, 1.1)
        if 0 < hp < 1: lift = math.sin(math.pi * hp) * 90; la, ra = 0.4 * math.sin(math.pi * hp), -0.4 * math.sin(math.pi * hp)
        sq = 0.012 * math.sin(lt * 2.4)
    P.draw(x.c, cx, feet_y, sc, la, ra, ll, rl, lift, sq, tilt)


def s_hook(x):
    x.label("UAE business owner?", 430, -1)
    x.rich([("AED 10,000", x.accent)], LEFT, 600, DISP + 16, -1)
    x.rich([("if you miss", x.ink)], LEFT, 720, DISP, -1)
    x.rich([("check #1.", x.ink)], LEFT, 840, DISP, -1)
    x.line("Can you tick all 5?", LEFT, 940, TITLE - 20, -1, x.ink2, bold=False)
    mr_dirham(x, "shock", 800, 1440, -1)


ITEMS = [
    ("Registered for Corporate Tax", "Even with zero profit. Late = AED 10,000."),
    ("Return filed within 9 months", "Year ends 31 Dec 2026? Due 30 Sep 2027."),
    ("Small Business Relief elected", "Revenue up to AED 3M. It's not automatic."),
    ("VAT registered past AED 375k", "Taxable supplies, last 12 months."),
    ("E-invoicing ASP by 31 Mar 2027", "Revenue under AED 50M. Live 1 Jul 2027."),
]
ITEM_T0, ITEM_GAP = 0.45, 1.45


def fit(x, s, size, maxw, bold=True):
    while x.width(s, size, bold) > maxw and size > 24:
        size -= 1
    return size


def s_checks(x):
    x.label("Tick all 5", 330, 0.0)
    tx = LEFT + 96; maxw = W - tx - 70
    for k, (title, sub) in enumerate(ITEMS):
        y = 470 + k * 196; t0 = ITEM_T0 + k * ITEM_GAP
        # checkbox
        sc = x.pop(t0, 0.35)
        if sc > 0:
            c = x.c; c.save(); c.translate(LEFT + 32, y - 16); c.scale(sc, sc)
            rr(c, -32, -32, 64, 64, 12); c.set_source_rgba(*x.ink, 0.8 * clamp(sc)); c.set_line_width(5); c.stroke()
            c.restore()
        # tick
        p = ease_out(prog(x.lt, t0 + 0.6, t0 + 0.9))
        if p > 0:
            c = x.c; c.save(); c.set_source_rgb(*OK_DK); c.set_line_width(10)
            c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
            pts = [(LEFT + 14, y - 18), (LEFT + 28, y - 2), (LEFT + 54, y - 38)]
            c.move_to(*pts[0])
            if p < 0.4:
                q = p / 0.4; c.line_to(pts[0][0] + (pts[1][0] - pts[0][0]) * q, pts[0][1] + (pts[1][1] - pts[0][1]) * q)
            else:
                q = (p - 0.4) / 0.6; c.line_to(*pts[1])
                c.line_to(pts[1][0] + (pts[2][0] - pts[1][0]) * q, pts[1][1] + (pts[2][1] - pts[1][1]) * q)
            c.stroke(); c.restore()
        x.line(title, tx, y, fit(x, title, LABEL + 8, maxw), t0 + 0.05)
        x.line(sub, tx, y + 52, fit(x, sub, NOTE, maxw, False), t0 + 0.2, x.ink2, bold=False)


def s_offer(x):
    x.label("Want the full checklist?", 500, 0.0)
    x.rich([("Comment", x.ink)], LEFT, 640, DISP, 0.12)
    x.rich([("CHECKLIST", x.accent)], LEFT, 760, DISP, 0.3)
    x.line("and I'll DM you the free PDF.", LEFT, 860, TITLE - 22, 0.55, x.ink2, bold=False)
    mr_dirham(x, "present", 800, 1430, 0.6)


def s_cta(x):
    x.rich([("Send this to", x.ink)], LEFT, 540, DISP, 0.0)
    x.rich([("whoever does", x.ink)], LEFT, 660, DISP, 0.12)
    x.rich([("your books.", x.accent)], LEFT, 780, DISP, 0.24)
    x.line("Follow for 1 UAE tax rule a day", LEFT, 870, LABEL + 2, 0.5, x.ink2, bold=False)
    mr_dirham(x, "thumbs", 800, 1400, 0.55)
    x.line("General information, not tax advice.", LEFT, 1440, NOTE, 0.8, x.ink2, bold=False)


scenes = [(2.8, "green", s_hook), (8.2, "cream", s_checks), (4.0, "green", s_offer), (3.4, "green", s_cta)]
OUT = "/home/claude/cine/checklist"
if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    if sys.argv[1:] == ["stills"]:
        render(scenes, OUT, stills=[0.0, 5.5, 10.6, 12.6, 14.6, 18.2]); sys.exit()
    dur, starts = render(scenes, OUT)
    hits = [starts[2] + 0.35]
    ticks = [starts[1] + ITEM_T0 + k * ITEM_GAP + 0.65 for k in range(5)]
    sound(dur, starts, hits, ticks, OUT + ".sfx.wav"); finish(OUT, dur)
