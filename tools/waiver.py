import sys
from ddcine import *


def s_hook(x):
    x.label("Late for Corporate Tax?", 470, -1)
    x.rich([("AED 10,000", x.accent)], LEFT, 640, DISP + 16, -1)
    x.rich([("fine.", x.ink)], LEFT, 760, DISP, -1)
    x.line("You may not have to pay it.", LEFT, 870, TITLE - 20, -1, x.ink2, bold=False)
    x.mascot("shock", 770, 1200, 0.5, -1)


def s_legal(x):
    x.rich([("100% legal.", x.accent)], LEFT, 760, DISP, 0.0)
    x.line("The FTA waives it", LEFT, 870, TITLE - 8, 0.25)
    x.line("if you do one thing.", LEFT, 950, TITLE - 8, 0.35)


def s_rule(x):
    x.label("The rule", 400, 0.0)
    x.line("File your first", LEFT, 500, TITLE - 16, 0.1)
    x.line("Corporate Tax return within", LEFT, 585, TITLE - 16, 0.2)
    x.rich([("7 months", x.accent)], LEFT, 760, DISP + 30, 0.4)
    x.line("of your first tax period ending.", LEFT, 850, LABEL + 4, 0.6, x.ink2, bold=False)
    # month bar: 9 slots, 7 filled in accent, 8-9 outlined, then 'normal deadline' marker at 9
    bx, by, bw, gap = LEFT, 960, 82, 10
    for m in range(9):
        k = x.pop(0.9 + m * 0.12, 0.3)
        if k <= 0: continue
        c = x.c; c.save(); c.translate(bx + m * (bw + gap) + bw / 2, by + 50); c.scale(k, k)
        rr(c, -bw / 2, -50, bw, 100, 14)
        if m < 7:
            c.set_source_rgb(*x.accent); c.fill()
        else:
            c.set_source_rgba(*x.ink, 0.45); c.set_line_width(4); c.stroke()
        x.text(str(m + 1), 0, 14, LABEL, x.bg if m < 7 else x.ink2, clamp(k), align="c")
        c.restore()
    x.line("Waiver window", bx, by + 160, NOTE + 2, 2.0, x.accent)
    x.line("Normal deadline: 9 months", bx + 7 * (bw + gap) - 250, by + 160, NOTE + 2, 2.2, x.ink2, bold=False)


def s_refund(x):
    x.label("Already paid it?", 560, 0.0)
    x.rich([("It's ", x.ink), ("refunded", x.accent)], LEFT, 690, DISP, 0.15)
    x.line("to your EmaraTax account,", LEFT, 790, TITLE - 16, 0.4, x.ink2, bold=False)
    x.line("if you meet the 7-month rule.", LEFT, 860, TITLE - 16, 0.5, x.ink2, bold=False)
    x.mascot("calc", 760, 1220, 0.44, 0.7)


def s_catch(x):
    x.label("The catch", 600, 0.0)
    x.rich([("First tax", x.ink)], LEFT, 730, DISP, 0.12)
    x.rich([("period ", x.ink), ("only.", x.accent)], LEFT, 850, DISP, 0.24)
    x.line("Miss month 7 and the waiver is gone.", LEFT, 960, LABEL + 4, 0.6, x.ink2, bold=False)


def s_cta(x):
    x.rich([("Send this", x.ink)], LEFT, 560, DISP, 0.0)
    x.rich([("to a ", x.ink), ("founder", x.accent)], LEFT, 680, DISP, 0.12)
    x.line("who registered late.", LEFT, 790, TITLE - 8, 0.35)
    x.line("Follow for 1 UAE tax rule a day", LEFT, 870, LABEL + 2, 0.55, x.ink2, bold=False)
    x.mascot("thumbs", 760, 1190, 0.46, 0.6)
    x.line("General information, not tax advice.", LEFT, 1440, NOTE, 0.9, x.ink2, bold=False)


scenes = [(2.8, "green", s_hook), (2.6, "green", s_legal), (5.0, "cream", s_rule),
          (3.6, "cream", s_refund), (3.0, "green", s_catch), (3.4, "green", s_cta)]
OUT = "/home/claude/cine/waiver"
if __name__ == "__main__":
    if sys.argv[1:] == ["stills"]:
        render(scenes, OUT, stills=[0.0, 4.0, 8.8, 12.4, 15.0, 19.0]); sys.exit()
    dur, starts = render(scenes, OUT)
    hits = [starts[1] + 0.05, starts[2] + 0.45, starts[4] + 0.3]
    ticks = [starts[2] + 0.9 + m * 0.12 for m in range(9)]
    sound(dur, starts, hits, ticks, OUT + ".sfx.wav"); finish(OUT, dur)
