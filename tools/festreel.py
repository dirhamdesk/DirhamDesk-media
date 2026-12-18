import sys
sys.path.insert(0, "/home/claude/cine")
import ctreel, burj
from ctreel import TOP, BOT
from ddcine import DISP, TITLE, GOLD, WHITE
D = "/home/claude/fest/"
which = sys.argv[1]
ctreel.D = D
ctreel.TOTAL = burj.TOTAL = 12.25 + 3.4
if which == "xmas":
    ctreel.SCENES = [D + "xmas.mp4"]
    burj.SEND = ("Send this to someone", "you'd like to thank.")
    ctreel.CAPS = [
        (0, -1, 3.0, TOP, [("Merry Christmas", DISP, WHITE, 105, -1), ("from Dirham Desk", TITLE, GOLD, 200, -1)]),
        (0, 3.1, 6.3, TOP, [("Wishing you a", TITLE, WHITE, 100, 0), ("calm, happy break.", TITLE, GOLD, 190, 0.8)]),
        (0, 6.4, 9.3, BOT, [("And a prosperous", TITLE, WHITE, 100, 0), ("new year ahead.", TITLE, GOLD, 190, 1.0)]),
    ]
else:
    ctreel.SCENES = [D + "ny.mp4"]
    burj.SEND = ("Send this to a business", "owner starting 2027.")
    ctreel.CAPS = [
        (0, -1, 2.85, TOP, [("Happy New Year", DISP, WHITE, 105, -1), ("2027", DISP, GOLD, 210, -1)]),
        (0, 2.9, 6.35, TOP, [("2027 is a big", DISP, WHITE, 115, 0), ("tax year.", DISP, GOLD, 225, 1.0)]),
        (0, 6.4, 9.3, BOT, [("Let's make your money", TITLE, WHITE, 100, 0), ("make sense.", DISP, GOLD, 215, 1.0)]),
    ]
if sys.argv[2] == "stills":
    print(ctreel.render(None, {int(x * 30) for x in [0.2, 4.6, 8.4, 11, 14.5]}))
else:
    print(ctreel.render(sys.argv[2]))
