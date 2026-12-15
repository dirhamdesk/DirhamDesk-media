import sys
from ddcine import *


def s_hook(x):
    x.label("E-invoicing alert", 470, -1)
    x.rich([("Turnover under", x.ink)], LEFT, 600, TITLE + 8, -1)
    x.rich([("AED 50 million?", x.accent)], LEFT, 720, DISP, -1)
    x.line("Your deadline is not July.", LEFT, 830, TITLE - 20, -1, x.ink2, bold=False)
    x.mascot("shock", 770, 1200, 0.5, -1)


def s_july(x):
    x.label("Most people remember", 560, 0.0)
    x.rich([("1 July 2027", x.ink)], LEFT, 720, DISP, 0.15)
    x.line("e-invoicing goes live", LEFT, 810, TITLE - 20, 0.35, x.ink2, bold=False)
    w = x.width("1 July 2027", DISP)
    x.strike(LEFT - 10, 690, LEFT + w + 10, 670, 1.3)
    x.chip("NOT YOUR FIRST DEADLINE", LEFT, 880, RED, 1.6, filled=True, size=LABEL)


def s_asp(x):
    x.label("First, you must appoint an", 560, 0.0)
    x.rich([("Accredited", x.accent)], LEFT, 690, DISP, 0.15)
    x.rich([("Service Provider", x.accent)], LEFT, 805, DISP - 14, 0.28)
    x.chip("ASP", LEFT, 870, x.ink, 0.8, filled=True, size=LABEL + 4)


def s_date(x):
    x.label("Your real deadline", 440, 0.0)
    x.rich([("31 March", x.accent)], LEFT, 610, FIG - 50, 0.12)
    x.rich([("2027", x.ink)], LEFT, 760, FIG - 50, 0.24)
    x.line("Appoint your ASP by this date.", LEFT, 860, LABEL + 6, 0.5, x.ink2, bold=False)
    x.mascot("point", 780, 1200, 0.46, 0.7)


def s_order(x):
    x.label("The order", 480, 0.0)
    x0, x1, y = LEFT + 20, W - LEFT - 20, 700
    lp = ease_out(prog(x.lt, 0.2, 1.1)); c = x.c
    c.set_source_rgba(*x.ink, 0.2); c.set_line_width(6); c.move_to(x0, y); c.line_to(x1, y); c.stroke()
    c.set_source_rgb(*x.accent); c.move_to(x0, y); c.line_to(x0 + (x1 - x0) * lp, y); c.stroke()
    for xx, d1, d2, t0, al in [(x0, "31 Mar 2027", "Appoint ASP", 0.25, "l"), (x1, "1 Jul 2027", "Go live", 1.0, "r")]:
        k = x.pop(t0)
        if k > 0:
            c.arc(xx, y, 22 * k, 0, 2 * math.pi); c.set_source_rgb(*x.accent); c.fill()
            x.text(d1, xx - (20 if al == "l" else -20), y - 50, LABEL + 6, x.ink, clamp(k), align=al)
            x.text(d2, xx - (20 if al == "l" else -20), y + 80, LABEL + 2, x.accent, clamp(k), align=al)
    x.line("Turnover AED 50M or more?", LEFT, 930, LABEL, 1.5, x.ink2, bold=False)
    x.line("Your go-live: 1 January 2027.", LEFT, 1000, LABEL + 6, 1.7)


def s_cta(x):
    x.rich([("Send this to your", x.ink)], LEFT, 560, TITLE + 8, 0.0)
    x.rich([("accounts team.", x.accent)], LEFT, 670, DISP - 10, 0.12)
    x.line("Follow for 1 UAE tax rule a day", LEFT, 780, LABEL + 2, 0.4, x.ink2, bold=False)
    x.mascot("thumbs", 760, 1180, 0.46, 0.6)
    x.line("General information, not tax advice.", LEFT, 1440, NOTE, 0.9, x.ink2, bold=False)


scenes = [(2.8, "green", s_hook), (3.4, "green", s_july), (3.0, "green", s_asp),
          (3.6, "cream", s_date), (3.6, "cream", s_order), (3.4, "green", s_cta)]
OUT = "/home/claude/cine/einv2"
if __name__ == "__main__":
    if sys.argv[1:] == ["stills"]:
        render(scenes, OUT, stills=[0.0, 5.6, 8.5, 11.5, 15.0, 19.0]); sys.exit()
    dur, starts = render(scenes, OUT)
    hits = [starts[1] + 1.3, starts[3] + 0.12, starts[4] + 1.0]
    ticks = [starts[4] + 0.25, starts[4] + 1.0]
    sound(dur, starts, hits, ticks, OUT + ".sfx.wav"); finish(OUT, dur)
