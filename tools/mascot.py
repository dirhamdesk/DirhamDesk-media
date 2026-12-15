"""Mr Dirham: original gold-coin mascot for Dirham Desk, drawn as vector art with cairo."""
import cairocffi as cairo, math

GOLD_HI = (0.93, 0.80, 0.38); GOLD = (0.79, 0.64, 0.15); GOLD_LO = (0.62, 0.48, 0.08)
INK = (0.13, 0.10, 0.03); GREEN = (0.04, 0.23, 0.17); WHITE = (1, 1, 1); RED = (0.84, 0.25, 0.22)


def _limb(c, x0, y0, cx1, cy1, x1, y1, w):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgb(*INK); c.set_line_width(w)
    c.move_to(x0, y0); c.curve_to(cx1, cy1, cx1, cy1, x1, y1); c.stroke()


def _glove(c, x, y, r, finger=None):
    c.set_line_width(r * 0.22)
    if finger:  # (dx, dy) direction for pointing finger / thumb
        dx, dy = finger
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_source_rgb(*INK); c.set_line_width(r * 0.95)
        c.move_to(x, y); c.line_to(x + dx * r * 2.1, y + dy * r * 2.1); c.stroke()
        c.set_source_rgb(*WHITE); c.set_line_width(r * 0.62)
        c.move_to(x, y); c.line_to(x + dx * r * 2.1, y + dy * r * 2.1); c.stroke()
    c.arc(x, y, r, 0, 2 * math.pi)
    c.set_source_rgb(*WHITE); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(r * 0.2); c.stroke()
    if finger:
        dx, dy = finger
        c.set_source_rgb(*WHITE); c.set_line_width(r * 0.62); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x + dx * r * 0.7, y + dy * r * 0.7); c.line_to(x + dx * r * 2.1, y + dy * r * 2.1); c.stroke()
    return
    c.arc(x, y, r, 0, 2 * math.pi)
    c.set_source_rgb(*INK); c.set_line_width(r * 0.2); c.stroke()


def draw(c, cx, cy, R, pose="point", expr=None, body=True):
    lw = R * 0.07
    expr = expr or {"shock": "shock"}.get(pose, "happy")
    # legs + shoes
    for s in ((-1, 1) if body else ()):
        _limb(c, cx + s * 0.32 * R, cy + 0.9 * R, cx + s * 0.34 * R, cy + 1.15 * R, cx + s * 0.36 * R, cy + 1.36 * R, lw * 1.15)
        c.save(); c.translate(cx + s * 0.46 * R, cy + 1.42 * R); c.scale(1, 0.55)
        c.arc(0, 0, 0.2 * R, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*GREEN); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(lw * 0.6); c.stroke()
    # arms (drawn before body so shoulders tuck under the coin)
    if pose == "point":
        arms = [((-0.95, 0.15), (-1.35, 0.35), (-1.3, 0.62), None),
                ((0.95, 0.0), (1.35, -0.2), (1.42, -0.72), (0.25, -0.97))]
    elif pose == "shock":
        arms = [((-0.95, 0.35), (-1.25, 0.3), (-0.72, 0.12), None),
                ((0.95, 0.35), (1.25, 0.3), (0.72, 0.12), None)]
    elif pose == "wave":
        arms = [((-0.95, 0.0), (-1.4, -0.2), (-1.38, -0.78), None),
                ((0.95, 0.0), (1.4, -0.2), (1.38, -0.78), None)]
    elif pose == "think":
        arms = [((-0.95, 0.15), (-1.35, 0.35), (-1.3, 0.62), None),
                ((0.9, 0.4), (0.95, 0.95), (0.42, 0.62), None)]
    elif pose == "calc":
        arms = [((-0.92, 0.3), (-1.1, 0.75), (-0.55, 0.82), None),
                ((0.92, 0.3), (1.1, 0.75), (0.55, 0.82), None)]
    elif pose == "none":
        arms = []
    else:  # thumbs
        arms = [((-0.95, 0.15), (-1.35, 0.35), (-1.3, 0.62), None),
                ((0.95, 0.15), (1.45, 0.25), (1.42, -0.18), (0.0, -1.0))]
    for (sx, sy), (mx, my), (hx, hy), _ in arms:
        _limb(c, cx + sx * R, cy + sy * R, cx + mx * R, cy + my * R, cx + hx * R, cy + hy * R, lw)
    # coin body
    g = cairo.RadialGradient(cx - 0.35 * R, cy - 0.4 * R, R * 0.1, cx, cy, R * 1.05)
    g.add_color_stop_rgb(0, *GOLD_HI); g.add_color_stop_rgb(0.65, *GOLD); g.add_color_stop_rgb(1, *GOLD_LO)
    c.arc(cx, cy, R, 0, 2 * math.pi); c.set_source(g); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(lw * 0.8); c.stroke()
    c.arc(cx, cy, R * 0.86, 0, 2 * math.pi); c.set_source_rgba(*GOLD_LO, 0.9); c.set_line_width(lw * 0.5); c.stroke()
    # rim notches
    for i in range(36):
        a = i * math.pi / 18
        c.move_to(cx + math.cos(a) * R * 0.9, cy + math.sin(a) * R * 0.9)
        c.line_to(cx + math.cos(a) * R * 0.98, cy + math.sin(a) * R * 0.98)
    c.set_source_rgba(*GOLD_LO, 0.55); c.set_line_width(lw * 0.25); c.stroke()
    # eyes
    ey = cy - 0.18 * R
    for s in (-1, 1):
        ex = cx + s * 0.3 * R
        c.save(); c.translate(ex, ey); c.scale(1, 1.18); c.arc(0, 0, 0.16 * R, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*WHITE); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(lw * 0.35); c.stroke()
        pdx = 0.04 * R if pose == "point" else (-0.04 * R if expr == "think" else 0)
        pr = 0.055 * R if expr == "shock" else 0.075 * R
        c.arc(ex + pdx, ey + 0.02 * R, pr, 0, 2 * math.pi); c.set_source_rgb(*INK); c.fill()
        c.arc(ex + pdx + 0.025 * R, ey - 0.01 * R, pr * 0.35, 0, 2 * math.pi); c.set_source_rgb(*WHITE); c.fill()
        if expr == "wink" and s == 1:
            c.save(); c.translate(ex, ey); c.scale(1, 1.18); c.arc(0, 0, 0.17 * R, 0, 2 * math.pi); c.restore()
            c.set_source(g); c.fill()
            c.move_to(ex - 0.12 * R, ey + 0.02 * R); c.curve_to(ex - 0.04 * R, ey - 0.06 * R, ex + 0.04 * R, ey - 0.06 * R, ex + 0.12 * R, ey + 0.02 * R)
            c.set_source_rgb(*INK); c.set_line_width(lw * 0.45); c.stroke()
        # glasses
        c.arc(ex, ey, 0.23 * R, 0, 2 * math.pi); c.set_source_rgb(*GREEN); c.set_line_width(lw * 0.55); c.stroke()
        # brows
        by = ey - (0.36 if expr == "shock" or (expr == "think" and s == 1) else 0.31) * R
        c.move_to(ex - 0.14 * R, by + s * (0.0 if pose == "shock" else 0.0)); c.curve_to(ex - 0.05 * R, by - 0.06 * R, ex + 0.05 * R, by - 0.06 * R, ex + 0.14 * R, by)
        c.set_source_rgb(*INK); c.set_line_width(lw * 0.5); c.stroke()
    c.move_to(cx - 0.07 * R, ey); c.line_to(cx + 0.07 * R, ey); c.set_source_rgb(*GREEN); c.set_line_width(lw * 0.5); c.stroke()
    # mouth
    my = cy + 0.25 * R
    if expr == "think":
        c.move_to(cx - 0.14 * R, my + 0.04 * R); c.curve_to(cx - 0.04 * R, my + 0.0 * R, cx + 0.06 * R, my + 0.08 * R, cx + 0.15 * R, my + 0.02 * R)
        c.set_source_rgb(*INK); c.set_line_width(lw * 0.5); c.stroke()
    elif expr == "shock":
        c.save(); c.translate(cx, my + 0.04 * R); c.scale(0.8, 1); c.arc(0, 0, 0.13 * R, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.35, 0.08, 0.06); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(lw * 0.4); c.stroke()
    else:
        c.move_to(cx - 0.24 * R, my - 0.03 * R)
        c.curve_to(cx - 0.12 * R, my + 0.2 * R, cx + 0.12 * R, my + 0.2 * R, cx + 0.24 * R, my - 0.03 * R)
        c.close_path(); c.set_source_rgb(0.35, 0.08, 0.06); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(lw * 0.4); c.stroke()
        c.move_to(cx - 0.16 * R, my + 0.01 * R); c.line_to(cx + 0.16 * R, my + 0.01 * R)
        c.line_to(cx + 0.13 * R, my + 0.05 * R); c.line_to(cx - 0.13 * R, my + 0.05 * R); c.close_path()
        c.set_source_rgb(*WHITE); c.fill()
    # tie
    ty = cy + 0.52 * R
    c.move_to(cx - 0.07 * R, ty); c.line_to(cx + 0.07 * R, ty); c.line_to(cx + 0.05 * R, ty + 0.09 * R); c.line_to(cx - 0.05 * R, ty + 0.09 * R); c.close_path()
    c.set_source_rgb(*GREEN); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(lw * 0.3); c.stroke()
    c.move_to(cx - 0.05 * R, ty + 0.09 * R); c.line_to(cx + 0.05 * R, ty + 0.09 * R); c.line_to(cx + 0.09 * R, ty + 0.36 * R)
    c.line_to(cx, ty + 0.44 * R); c.line_to(cx - 0.09 * R, ty + 0.36 * R); c.close_path()
    c.set_source_rgb(*GREEN); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(lw * 0.3); c.stroke()
    if pose == "calc":
        x0, y0 = cx - 0.42 * R, cy + 0.5 * R
        c.rectangle(x0, y0, 0.84 * R, 0.62 * R); c.set_source_rgb(0.2, 0.22, 0.24); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(lw * 0.4); c.stroke()
        c.rectangle(x0 + 0.08 * R, y0 + 0.07 * R, 0.68 * R, 0.16 * R); c.set_source_rgb(0.72, 0.85, 0.72); c.fill()
        for i in range(3):
            for j in range(4):
                c.rectangle(x0 + 0.1 * R + j * 0.17 * R, y0 + 0.3 * R + i * 0.1 * R, 0.12 * R, 0.07 * R)
        c.set_source_rgb(0.9, 0.9, 0.9); c.fill()
    # hands on top
    for _, _, (hx, hy), f in arms:
        _glove(c, cx + hx * R, cy + hy * R, 0.13 * R, f)


def pose_png(pose, path, R=300):
    W, H = int(R * 3.4), int(R * 3.1)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    draw(c, W / 2, R * 1.25, R, pose); s.write_to_png(path)


if __name__ == "__main__":
    for p in ("point", "shock", "thumbs"):
        pose_png(p, f"/home/claude/mascot/mr-dirham-{p}.png")
    W, H = 2400, 900
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    c.set_source_rgb(0.06, 0.30, 0.23); c.paint()
    for i, p in enumerate(["point", "shock", "thumbs"]):
        draw(c, 400 + i * 800, 380, 230, p)
    s.write_to_png("/home/claude/mascot/sheet.png")
