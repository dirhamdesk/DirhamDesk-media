import sys
from ddcine import *

def s_hook(x):
    x.label("Freelancer in the UAE?", 470, -1)
    x.rich([("AED 10,000", x.accent)], LEFT, 640, DISP + 16, -1)
    x.rich([("fine.", x.ink)], LEFT, 760, DISP, -1)
    x.line("Before she owed any tax.", LEFT, 870, TITLE - 20, -1, x.ink2, bold=False)
    x.chip("TAX OWED: AED 0", LEFT, 960, RED, -1)

def s_belief(x):
    x.label("What she thought", 560, 0.0)
    x.line("\u201cCorporate Tax is", LEFT, 690, TITLE + 4, 0.1)
    x.line("only for companies.\u201d", LEFT, 790, TITLE + 4, 0.2)
    x.strike(LEFT - 10, 668, LEFT + 610, 668, 1.0)
    x.strike(LEFT - 10, 768, LEFT + 720, 768, 1.25)
    x.chip("NOT QUITE", LEFT, 880, RED, 1.6, filled=True)

def s_turnover(x):
    x.label("Her business turnover last year", 520, 0.0)
    x.rich([("AED 1M+", x.accent)], LEFT, 740, FIG - 40, 0.2)
    x.line("from freelance work.", LEFT, 850, TITLE - 16, 0.45, x.ink2, bold=False)
    x.mascot("calc", 770, 1200, 0.46, 0.6)

def s_taxable(x):
    x.label("The rule", 560, 0.0)
    x.line("Business turnover over", LEFT, 680, TITLE - 8, 0.1)
    x.rich([("AED 1M", x.accent), (" in a year =", x.ink)], LEFT, 790, DISP - 16, 0.25)
    x.rich([("taxable person.", x.ink)], LEFT, 900, DISP - 16, 0.4)

def s_deadline(x):
    x.label("Register by", 520, 0.0)
    x.rich([("31 March", x.accent)], LEFT, 690, FIG - 50, 0.15)
    x.line("of the following year.", LEFT, 800, TITLE - 8, 0.4)
    x.line("Late = AED 10,000 penalty.", LEFT, 880, LABEL + 4, 0.6, x.ink2, bold=False)

def s_salary(x):
    x.label("Good to know", 600, 0.0)
    x.rich([("Salary ", x.ink), ("doesn't", x.accent)], LEFT, 730, DISP, 0.12)
    x.rich([("count.", x.ink)], LEFT, 850, DISP, 0.24)
    x.line("Only business turnover does.", LEFT, 960, LABEL + 4, 0.5, x.ink2, bold=False)

def s_cta(x):
    x.rich([("Send this", x.ink)], LEFT, 560, DISP, 0.0)
    x.rich([("to a ", x.ink), ("freelancer", x.accent)], LEFT, 680, DISP, 0.12)
    x.line("who's earning well.", LEFT, 790, TITLE - 8, 0.35)
    x.line("Follow for 1 UAE tax rule a day", LEFT, 870, LABEL + 2, 0.55, x.ink2, bold=False)
    x.mascot("thumbs", 770, 1120, 0.40, 0.6)
    x.line("General information, not tax advice.", LEFT, 1440, NOTE, 0.9, x.ink2, bold=False)

scenes = [(2.6, "green", s_hook), (2.6, "green", s_belief), (3.0, "green", s_turnover),
          (3.2, "cream", s_taxable), (3.6, "cream", s_deadline), (3.0, "cream", s_salary), (4.0, "green", s_cta)]
OUT = "/home/claude/cine/freelancer"
if __name__ == "__main__":
    if sys.argv[1:] == ["stills"]:
        render(scenes, OUT, stills=[0.0, 4.4, 7.4, 10.2, 13.6, 20.5]); sys.exit()
    dur, starts = render(scenes, OUT)
    hits = [starts[1] + 1.0, starts[3] + 0.3, starts[4] + 0.2]
    sound(dur, starts, hits, [], OUT + ".sfx.wav"); finish(OUT, dur)
