import sys
from ddcine import *

ITEMS = ["Office rent", "Staff party", "Client dinner", "Speeding fine",
         "Your Corporate Tax bill", "Dividends you pay yourself", "Staff salaries", "FTA late-filing penalty"]
ANS = [("YES", OK), ("YES", OK), ("50%", None), ("NO", RED), ("NO", RED), ("NO", RED), ("YES", OK), ("NO", RED)]


def s_hook(x):
    x.label("UAE Corporate Tax quiz", 470, -1)
    x.rich([("Can you", x.ink)], LEFT, 600, DISP, -1)
    x.rich([("get ", x.ink), ("8/8?", x.accent)], LEFT, 720, DISP, -1)
    x.line("Is it deductible: yes or no?", LEFT, 830, TITLE - 18, -1, x.ink2, bold=False)
    x.mascot("think", 760, 1190, 0.5, -1)


def item(i):
    def f(x):
        x.line(f"{i + 1:02d}", LEFT, 700, FIG, 0.0, x.accent)
        x.line(f"/ 08", LEFT + x.width(f"{i + 1:02d}", FIG) + 24, 700, LABEL, 0.1, x.ink2)
        words = ITEMS[i].split(" ")
        l1, l2 = (ITEMS[i], "") if len(ITEMS[i]) <= 16 else (" ".join(words[:2]), " ".join(words[2:]))
        x.line(l1, LEFT, 850, TITLE + 4, 0.1)
        if l2: x.line(l2, LEFT, 935, TITLE + 4, 0.18)
        yb = 1010 if l2 else 930
        w = x.chip("YES", LEFT, yb, OK, 0.35) or 0
        x.chip("NO", LEFT + w + 30, yb, RED, 0.45)
    return f


def s_lock(x):
    x.rich([("Lock in", x.ink)], LEFT, 760, DISP, 0.0)
    x.rich([("your score.", x.accent)], LEFT, 880, DISP, 0.12)


def s_answers(x):
    x.label("Answers", 380, 0.0)
    for i, (it, (a, col)) in enumerate(zip(ITEMS, ANS)):
        y = 470 + i * 118; t0 = 0.25 + i * 0.32
        x.line(f"{i + 1}", LEFT, y + 46, LABEL + 4, t0, x.ink2)
        x.line(it, LEFT + 60, y + 46, LABEL + 6, t0, x.ink, bold=False)
        x.chip(a, W - LEFT - x.width(a, LABEL + 4) - (LABEL + 4) * 1.4, y, col or x.accent, t0 + 0.12, filled=True, size=LABEL + 4)


def s_cta(x):
    x.rich([("Comment", x.ink)], LEFT, 560, DISP, 0.0)
    x.rich([("your ", x.ink), ("score.", x.accent)], LEFT, 680, DISP, 0.12)
    x.line("Send this to the person", LEFT, 800, TITLE - 22, 0.4, x.ink2, bold=False)
    x.line("who does your books.", LEFT, 860, TITLE - 22, 0.5, x.ink2, bold=False)
    x.mascot("thumbs", 760, 1180, 0.46, 0.6)
    x.line("General information, not tax advice.", LEFT, 1440, NOTE, 0.9, x.ink2, bold=False)


scenes = [(2.8, "green", s_hook)] + [(1.75, "green", item(i)) for i in range(8)] + \
         [(1.3, "green", s_lock), (7.0, "cream", s_answers), (3.4, "green", s_cta)]
OUT = "/home/claude/cine/quiz"
if __name__ == "__main__":
    if sys.argv[1:] == ["stills"]:
        render(scenes, OUT, stills=[2.6, 4.2, 12.6, 18.8, 23.5, 26.5]); sys.exit()
    dur, starts = render(scenes, OUT)
    hits = [starts[1] + 0.05, starts[10] + 0.05, starts[11]]
    ticks = [s + 0.4 for s in starts[1:9]] + [starts[10] + 0.25 + i * 0.32 + 0.12 for i in range(8)]
    sound(dur, starts, hits, ticks, OUT + ".sfx.wav"); finish(OUT, dur)
