import sys
sys.path.insert(0, "/home/claude/cine")
import ctreel, burj
from ctreel import TOP, BOT
from ddcine import DISP, TITLE, GOLD, WHITE
D = "/home/claude/sbr/"
ctreel.D = D
ctreel.SCENES = [D + "s1.mp4", D + "s2.mp4", D + "s3.mp4"]
burj.SEND = ("Send this to a business", "owner under AED 3M.")
ctreel.CAPS = [
    (0, -1, 3.0, TOP, [("Small business", DISP, WHITE, 105, -1), ("in the UAE?", DISP, GOLD, 210, -1)]),
    (0, 3.05, 6.0, TOP, [("Revenue under", DISP, WHITE, 115, 0), ("AED 3 million?", DISP, GOLD, 225, 0.9)]),
    (0, 6.05, 12.25, TOP, [("You might pay", TITLE, WHITE, 100, 0), ("0% Corporate Tax.", TITLE, GOLD, 190, 1.1)]),
    (1, 0.0, 3.4, TOP, [("Small Business", DISP, WHITE, 115, 0), ("Relief (SBR)", DISP, GOLD, 225, 0.7)]),
    (1, 3.45, 6.3, TOP, [("But it's NOT", DISP, WHITE, 115, 0), ("automatic.", DISP, GOLD, 225, 0.6)]),
    (1, 6.35, 12.25, BOT, [("Elect it in your", TITLE, WHITE, 100, 0), ("Corporate Tax return.", TITLE, GOLD, 190, 1.2)]),
    (2, 0.1, 3.1, TOP, [("Still register.", DISP, WHITE, 115, 0), ("Still file.", DISP, GOLD, 225, 1.6)]),
    (2, 3.15, 6.1, TOP, [("For tax periods ending", TITLE, WHITE, 100, 0), ("by 31 Dec 2029.", TITLE, GOLD, 190, 1.0)]),
    (2, 6.2, 9.0, BOT, [("Save this", DISP, WHITE, 115, 0), ("before your return.", TITLE, GOLD, 215, 0.8)]),
]
if __name__ == "__main__":
    if sys.argv[1] == "stills":
        ts = [0.2, 4.8, 8.5, 12.25 + 2, 12.25 + 5, 12.25 + 8.5, 24.5 + 2.4, 24.5 + 5, 24.5 + 8, 24.5 + 10.5, 38]
        print(ctreel.render(None, {int(x * 30) for x in ts}))
    else:
        print(ctreel.render(sys.argv[2]))
