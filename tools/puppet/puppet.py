"""Cut-out puppet of the 3D Mr. Dirham: legs, body, arms rotate around hip/shoulder pivots."""
import cairocffi as cairo, json, math

D = "/home/claude/puppet/"
L = {k: cairo.ImageSurface.create_from_png(D + k + ".png") for k in ["body", "left_arm", "right_arm", "left_leg", "right_leg"]}
PIV = json.load(open(D + "pivots.json"))
IW, IH = L["body"].get_width(), L["body"].get_height()


def _part(c, name, ang):
    px, py = PIV[name]
    c.save(); c.translate(px, py); c.rotate(ang); c.translate(-px, -py)
    c.set_source_surface(L[name], 0, 0); c.paint(); c.restore()


def draw(c, x, feet_y, scale, la=0.0, ra=0.0, ll=0.0, rl=0.0, lift=0.0, sq=0.0, tilt=0.0, shadow=True):
    """la/ra: arm angles (radians, negative = raise outward), ll/rl: leg angles, lift: px above floor."""
    if shadow:
        k = max(0.3, 1 - lift / 400)
        c.save(); c.translate(x, feet_y + 4); c.scale(1, 0.13)
        g = cairo.RadialGradient(0, 0, 0, 0, 0, IW * scale * 0.48 * k)
        g.add_color_stop_rgba(0, 0, 0, 0, 0.45 * k); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.arc(0, 0, IW * scale * 0.48 * k, 0, 2 * math.pi); c.set_source(g); c.fill(); c.restore()
    c.save(); c.translate(x, feet_y - lift); c.rotate(tilt); c.scale(scale * (1 - sq * 0.6), scale * (1 + sq))
    c.translate(-IW / 2, -IH)
    _part(c, "left_leg", ll); _part(c, "right_leg", rl)
    c.set_source_surface(L["body"], 0, 0); c.paint()
    _part(c, "left_arm", la); _part(c, "right_arm", ra)
    c.restore()


if __name__ == "__main__":
    W, H = 2400, 760
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    c.set_source_rgb(0.0, 0.39, 0.43); c.paint()
    poses = [dict(), dict(la=0.25, ra=-0.25, ll=0.25, rl=-0.25), dict(la=-0.25, ra=0.25, ll=-0.25, rl=0.25),
             dict(ra=-0.6), dict(la=0.5, ra=-0.5, lift=60, sq=0.06)]
    for i, p in enumerate(poses):
        draw(c, 240 + i * 480, 720, 0.6, **p)
    s.write_to_png(D + "pose_test.png")
