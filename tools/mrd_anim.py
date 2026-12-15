"""Animated Mr D: walk cycle, blink, talking mouth, gestures, 2.5D coin shading."""
import cairocffi as cairo, math

GOLD_HI = (0.96, 0.84, 0.45); GOLD = (0.80, 0.64, 0.15); GOLD_LO = (0.55, 0.41, 0.06); EDGE = (0.45, 0.33, 0.04)
INK = (0.13, 0.10, 0.03); TIE = (0.04, 0.23, 0.17); WHITE = (1, 1, 1); MOUTH = (0.35, 0.08, 0.06)

GEST = {
    "rest":   [((-0.95, 0.20), (-1.22, 0.48), (-1.12, 0.80), None), ((0.95, 0.20), (1.22, 0.48), (1.12, 0.80), None)],
    "wave":   [((-0.95, 0.20), (-1.22, 0.48), (-1.12, 0.80), None), ((0.95, 0.05), (1.40, -0.15), (1.38, -0.78), None)],
    "point":  [((-0.95, 0.20), (-1.22, 0.48), (-1.12, 0.80), None), ((0.95, 0.00), (1.35, -0.20), (1.42, -0.72), (0.25, -0.97))],
    "calc":   [((-0.92, 0.30), (-1.10, 0.75), (-0.55, 0.82), None), ((0.92, 0.30), (1.10, 0.75), (0.55, 0.82), None)],
    "think":  [((-0.95, 0.20), (-1.22, 0.48), (-1.12, 0.80), None), ((0.90, 0.40), (0.98, 0.95), (0.42, 0.62), None)],
    "thumbs": [((-0.95, 0.20), (-1.22, 0.48), (-1.12, 0.80), None), ((0.95, 0.15), (1.45, 0.25), (1.42, -0.18), (0.0, -1.0))],
    "shock":  [((-0.95, 0.35), (-1.25, 0.30), (-0.72, 0.12), None), ((0.95, 0.35), (1.25, 0.30), (0.72, 0.12), None)],
}


def lerp(a, b, k): return a + (b - a) * k
def lp(p, q, k): return (lerp(p[0], q[0], k), lerp(p[1], q[1], k))


def arms_for(gest_from, gest_to, k, t, walk_phase=None):
    A = []
    for s in range(2):
        a, b = GEST[gest_from][s], GEST[gest_to][s]
        sh, mid, hand = lp(a[0], b[0], k), lp(a[1], b[1], k), lp(a[2], b[2], k)
        finger = b[3] if k > 0.6 else (a[3] if k < 0.4 else None)
        if gest_to == "wave" and s == 1 and k > 0.9:
            hand = (hand[0] + math.sin(t * 9) * 0.12, hand[1])
        if walk_phase is not None:
            sw = math.sin(walk_phase + (math.pi if s else 0)) * 0.28
            hand = (hand[0] + sw, hand[1] - abs(sw) * 0.2); mid = (mid[0] + sw * 0.5, mid[1])
        A.append((sh, mid, hand, finger))
    return A


def _limb(c, p0, p1, p2, w):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*INK); c.set_line_width(w)
    c.move_to(*p0); c.curve_to(*p1, *p1, *p2); c.stroke()


def _glove(c, x, y, r, finger):
    c.arc(x, y, r, 0, 2 * math.pi); c.set_source_rgb(*WHITE); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(r * 0.2); c.stroke()
    if finger:
        dx, dy = finger; c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_source_rgb(*INK); c.set_line_width(r * 0.95)
        c.move_to(x + dx * r * 0.7, y + dy * r * 0.7); c.line_to(x + dx * r * 2.1, y + dy * r * 2.1); c.stroke()
        c.set_source_rgb(*WHITE); c.set_line_width(r * 0.62)
        c.move_to(x + dx * r * 0.7, y + dy * r * 0.7); c.line_to(x + dx * r * 2.1, y + dy * r * 2.1); c.stroke()


def draw(c, cx, cy, R, t, arms, walk_phase=None, blink=0.0, mouth=0.0, expr="happy", look=(0, 0), calc=False, brow_up=0.0):
    lw = R * 0.07
    bob = abs(math.sin(walk_phase)) * 0.06 * R if walk_phase is not None else math.sin(t * 2.2) * 0.015 * R
    by = cy - bob
    # ground shadow
    c.save(); c.translate(cx, cy + 1.55 * R); c.scale(1, 0.16)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, R * 1.1)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.35); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.arc(0, 0, R * 1.1, 0, 2 * math.pi); c.set_source(g); c.fill(); c.restore()
    # legs
    for k, s in enumerate((-1, 1)):
        hip = (cx + s * 0.32 * R, by + 0.9 * R)
        if walk_phase is not None:
            ph = walk_phase + (math.pi if k else 0)
            fx = cx + s * 0.36 * R + math.sin(ph) * 0.3 * R; fy = cy + 1.38 * R - max(0, math.cos(ph)) * 0.14 * R
        else:
            fx, fy = cx + s * 0.36 * R, cy + 1.38 * R
        _limb(c, hip, ((hip[0] + fx) / 2, (hip[1] + fy) / 2), (fx, fy), lw * 1.15)
        c.save(); c.translate(fx + s * 0.1 * R, fy + 0.04 * R); c.scale(1, 0.55)
        c.arc(0, 0, 0.2 * R, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*TIE); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(lw * 0.6); c.stroke()
    P = lambda p: (cx + p[0] * R, by + p[1] * R)
    for sh, mid, hand, _ in arms:
        _limb(c, P(sh), P(mid), P(hand), lw)
    # coin thickness (2.5D edge)
    c.arc(cx + 0.07 * R, by + 0.05 * R, R, 0, 2 * math.pi); c.set_source_rgb(*EDGE); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(lw * 0.8); c.stroke()
    # face of coin
    g = cairo.RadialGradient(cx - 0.4 * R, by - 0.45 * R, R * 0.05, cx, by, R * 1.05)
    g.add_color_stop_rgb(0, *GOLD_HI); g.add_color_stop_rgb(0.6, *GOLD); g.add_color_stop_rgb(1, *GOLD_LO)
    c.arc(cx, by, R, 0, 2 * math.pi); c.set_source(g); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(lw * 0.8); c.stroke()
    c.arc(cx, by, R * 0.86, 0, 2 * math.pi); c.set_source_rgba(*GOLD_LO, 0.8); c.set_line_width(lw * 0.5); c.stroke()
    for i in range(36):
        a = i * math.pi / 18
        c.move_to(cx + math.cos(a) * R * 0.9, by + math.sin(a) * R * 0.9); c.line_to(cx + math.cos(a) * R * 0.98, by + math.sin(a) * R * 0.98)
    c.set_source_rgba(*GOLD_LO, 0.5); c.set_line_width(lw * 0.25); c.stroke()
    # moving specular sheen
    sx = cx - 0.45 * R + math.sin(t * 0.8) * 0.08 * R
    c.save(); c.translate(sx, by - 0.55 * R); c.rotate(-0.6); c.scale(1, 0.38)
    sg = cairo.RadialGradient(0, 0, 0, 0, 0, 0.32 * R)
    sg.add_color_stop_rgba(0, 1, 1, 1, 0.55); sg.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.arc(0, 0, 0.32 * R, 0, 2 * math.pi); c.set_source(sg); c.fill(); c.restore()
    # eyes
    ey = by - 0.18 * R
    for s in (-1, 1):
        ex = cx + s * 0.3 * R
        c.save(); c.translate(ex, ey); c.scale(1, 1.18); c.arc(0, 0, 0.16 * R, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*WHITE); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(lw * 0.35); c.stroke()
        pr = 0.055 * R if expr == "shock" else 0.075 * R
        px, py = ex + look[0] * 0.05 * R, ey + 0.02 * R + look[1] * 0.05 * R
        c.arc(px, py, pr, 0, 2 * math.pi); c.set_source_rgb(*INK); c.fill()
        c.arc(px + 0.025 * R, py - 0.03 * R, pr * 0.35, 0, 2 * math.pi); c.set_source_rgb(*WHITE); c.fill()
        if blink > 0:  # eyelid
            h = 0.19 * 2 * R * blink
            c.save(); c.translate(ex, ey); c.scale(1, 1.18); c.arc(0, 0, 0.165 * R, 0, 2 * math.pi); c.restore()
            c.save(); c.clip(); c.rectangle(ex - 0.2 * R, ey - 0.2 * R, 0.4 * R, h); c.set_source_rgb(*GOLD); c.fill()
            c.restore()
            c.move_to(ex - 0.15 * R, ey - 0.19 * R + h); c.line_to(ex + 0.15 * R, ey - 0.19 * R + h)
            c.set_source_rgb(*INK); c.set_line_width(lw * 0.35); c.stroke()
        c.arc(ex, ey, 0.23 * R, 0, 2 * math.pi); c.set_source_rgb(*TIE); c.set_line_width(lw * 0.55); c.stroke()
        brow = ey - (0.37 if expr == "shock" else 0.31) * R - mouth * 0.02 * R - brow_up * 0.07 * R
        c.move_to(ex - 0.14 * R, brow); c.curve_to(ex - 0.05 * R, brow - 0.06 * R, ex + 0.05 * R, brow - 0.06 * R, ex + 0.14 * R, brow)
        c.set_source_rgb(*INK); c.set_line_width(lw * 0.5); c.stroke()
    c.move_to(cx - 0.07 * R, ey); c.line_to(cx + 0.07 * R, ey); c.set_source_rgb(*TIE); c.set_line_width(lw * 0.5); c.stroke()
    # mouth: smile shape that opens with `mouth`
    my = by + 0.24 * R; w = 0.22 * R * (1 - 0.25 * mouth); h = 0.06 * R + mouth * 0.16 * R
    if expr == "shock" and mouth < 0.1:
        c.save(); c.translate(cx, my + 0.04 * R); c.scale(0.8, 1); c.arc(0, 0, 0.13 * R, 0, 2 * math.pi); c.restore()
    else:
        c.move_to(cx - w, my - 0.02 * R)
        c.curve_to(cx - w * 0.6, my + h * 1.3, cx + w * 0.6, my + h * 1.3, cx + w, my - 0.02 * R)
        c.curve_to(cx + w * 0.4, my + 0.02 * R, cx - w * 0.4, my + 0.02 * R, cx - w, my - 0.02 * R)
    c.set_source_rgb(*MOUTH); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(lw * 0.4); c.stroke()
    if not (expr == "shock" and mouth < 0.1):
        c.move_to(cx - w * 0.7, my + 0.005 * R); c.line_to(cx + w * 0.7, my + 0.005 * R)
        c.line_to(cx + w * 0.55, my + 0.05 * R); c.line_to(cx - w * 0.55, my + 0.05 * R); c.close_path()
        c.set_source_rgb(*WHITE); c.fill()
        if mouth > 0.3:  # tongue
            c.save(); c.translate(cx, my + h * 0.85); c.scale(1, 0.5); c.arc(0, 0, w * 0.4, 0, 2 * math.pi); c.restore()
            c.set_source_rgb(0.85, 0.35, 0.35); c.fill()
    # tie
    ty = by + 0.52 * R
    c.move_to(cx - 0.07 * R, ty); c.line_to(cx + 0.07 * R, ty); c.line_to(cx + 0.05 * R, ty + 0.09 * R); c.line_to(cx - 0.05 * R, ty + 0.09 * R); c.close_path()
    c.set_source_rgb(*TIE); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(lw * 0.3); c.stroke()
    sway = math.sin((walk_phase or 0) * 2) * 0.03 * R if walk_phase is not None else 0
    c.move_to(cx - 0.05 * R, ty + 0.09 * R); c.line_to(cx + 0.05 * R, ty + 0.09 * R); c.line_to(cx + 0.09 * R + sway, ty + 0.36 * R)
    c.line_to(cx + sway, ty + 0.44 * R); c.line_to(cx - 0.09 * R + sway, ty + 0.36 * R); c.close_path()
    c.set_source_rgb(*TIE); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(lw * 0.3); c.stroke()
    if calc:
        x0, y0 = cx - 0.42 * R, by + 0.5 * R
        c.rectangle(x0, y0, 0.84 * R, 0.62 * R); c.set_source_rgb(0.2, 0.22, 0.24); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(lw * 0.4); c.stroke()
        c.rectangle(x0 + 0.08 * R, y0 + 0.07 * R, 0.68 * R, 0.16 * R); c.set_source_rgb(0.72, 0.85, 0.72); c.fill()
        for i in range(3):
            for j in range(4):
                c.rectangle(x0 + 0.1 * R + j * 0.17 * R, y0 + 0.3 * R + i * 0.1 * R, 0.12 * R, 0.07 * R)
        c.set_source_rgb(0.9, 0.9, 0.9); c.fill()
    for _, _, hand, f in arms:
        _glove(c, *P(hand), 0.13 * R, f)
