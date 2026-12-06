"""Ralenti marks (F4 full logo, F5 icon) as SVG and as Android VectorDrawable.

Usage: python3 tools/gen_brand.py app/src/main/res OUT_DIR   (OUT_DIR gets f4.svg and f5.svg,
used to render the 640x360 launcher banner in drawable-xhdpi/banner.png).

Same geometry as the brand study page: a basketball, a football in relief, two ghost
poses morphing from circle to triangle, and the solid play triangle.
Each element is (kind, attrs) so it can be written in both formats.
"""
import math, sys, os

f2 = lambda n: f"{n:.2f}".rstrip("0").rstrip(".")
N = 96

def shape(cx, cy, R, t):
    rho, rc = R / 2, R * 0.64
    pts = []
    for i in range(N):
        th = i / N * 2 * math.pi
        deg = math.degrees(th)
        phi = (deg % 120 + 120) % 120 - 60
        tri = min(rho / math.cos(math.radians(phi)), R * 0.93)
        r = rc + (tri - rc) * t
        pts.append((cx + r * math.cos(th), cy + r * math.sin(th)))
    return "M" + "L".join(f"{f2(x)} {f2(y)}" for x, y in pts) + "Z"

def circle(cx, cy, r):
    return (f"M{f2(cx-r)} {f2(cy)}A{f2(r)} {f2(r)} 0 1 0 {f2(cx+r)} {f2(cy)}"
            f"A{f2(r)} {f2(r)} 0 1 0 {f2(cx-r)} {f2(cy)}Z")

def wrap(u, v):
    d = math.hypot(u, v)
    if d < 1e-6: return 0.0, 0.0
    th = min(d * 1.22, math.pi / 2)
    k = math.sin(th) / d
    return u * k, v * k

def wpath(polys, cx, cy, r, closed=True):
    out_d = ""
    for pts in polys:
        out = []
        n = len(pts) if closed else len(pts) - 1
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            for k in range(10):
                t = k / 10
                out.append(wrap(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        if not closed: out.append(wrap(*pts[-1]))
        out_d += "M" + "L".join(f"{f2(cx+x*r)} {f2(cy+y*r)}" for x, y in out) + ("Z" if closed else "")
    return out_d

def pent(x, y, R, rot):
    return [(x + R * math.cos(math.radians(rot + k * 72)), y + R * math.sin(math.radians(rot + k * 72))) for k in range(5)]

# Elements: ("fill", d, alpha) | ("stroke", d, alpha, width) | ("clip", d) opens a clipped group | ("end",)
def ball_common(cx, cy, r, o, sw, fill):
    els = []
    if fill: els.append(("fill", circle(cx, cy, r), o * fill))
    els.append(("stroke", circle(cx, cy, r), o, sw))
    return els

def basket(cx, cy, r, o, sw, fill=0):
    els = ball_common(cx, cy, r, o, sw, fill)
    d = (f"M{f2(cx)} {f2(cy-r)}V{f2(cy+r)}M{f2(cx-r)} {f2(cy)}H{f2(cx+r)}"
         f"M{f2(cx-r*.72)} {f2(cy-r*.7)}Q{f2(cx-r*.18)} {f2(cy)} {f2(cx-r*.72)} {f2(cy+r*.7)}"
         f"M{f2(cx+r*.72)} {f2(cy-r*.7)}Q{f2(cx+r*.18)} {f2(cy)} {f2(cx+r*.72)} {f2(cy+r*.7)}")
    els.append(("stroke", d, o, sw * .8))
    return els

def foot(cx, cy, r, o, sw, fill=0):
    els = ball_common(cx, cy, r, o, sw, fill)
    S = .36
    centre = pent(0, 0, S, -90)
    outer, seams = [], []
    for k in range(5):
        a = math.radians(-90 + k * 72); d = 1.0; R2 = S * .95
        outer.append(pent(d * math.cos(a), d * math.sin(a), R2, -90 + k * 72 + 180))
        seams.append([(S * math.cos(a), S * math.sin(a)), ((d - R2) * math.cos(a), (d - R2) * math.sin(a))])
    for k in range(5):
        A, B = outer[k], outer[(k + 1) % 5]
        _, p, q = min((math.hypot(p[0]-q[0], p[1]-q[1]), p, q) for p in A for q in B)
        m = ((p[0] + q[0]) / 2 * 1.25, (p[1] + q[1]) / 2 * 1.25)
        seams += [[p, m], [m, q], [m, (m[0] * 1.4, m[1] * 1.4)]]
    els.append(("clip", circle(cx, cy, r)))
    els.append(("fill", wpath([centre] + outer, cx, cy, r), o))
    els.append(("stroke", wpath(seams, cx, cy, r, False), o, sw * .6))
    els.append(("end",))
    return els

def ghost(cx, cy, R, t, o, sw, fill):
    d = shape(cx, cy, R, t)
    return [("fill", d, o * fill), ("stroke", d, o, sw)]

def solid(cx, cy, R):
    return [("fill", shape(cx, cy, R, 1), 1)]

def f4():   # full logo, viewport 160x60
    return (basket(14, 30, 11.5, .55, 2.1, .14) + foot(50, 30, 14, .85, 2.3, .2)
            + ghost(83, 30, 19, .35, .85, 2.4, .22 / .85) + ghost(106, 30, 21, .7, .95, 2.4, .3 / .95)
            + solid(133, 30, 25)), (160, 60)

def f5(scale=1.0, dx=0, dy=0):   # icon, viewport 64x64
    s = lambda v: v * scale
    return foot(dx + s(19), dy + s(32), s(13), .8, s(2.6), .18) + solid(dx + s(40), dy + s(32), s(22))

def svg(els, w, h, color):
    out, depth = [], 0
    for i, e in enumerate(els):
        if e[0] == "fill":
            out.append(f'<path d="{e[1]}" fill="{color}" fill-opacity="{f2(e[2])}"/>')
        elif e[0] == "stroke":
            out.append(f'<path d="{e[1]}" fill="none" stroke="{color}" stroke-opacity="{f2(e[2])}" stroke-width="{f2(e[3])}" stroke-linejoin="round"/>')
        elif e[0] == "clip":
            out.append(f'<clipPath id="c{i}"><path d="{e[1]}"/></clipPath><g clip-path="url(#c{i})">')
        else:
            out.append("</g>")
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">' + "".join(out) + "</svg>"

def vector(els, w, h, color, size_w, size_h, comment):
    out = []
    for e in els:
        if e[0] == "fill":
            out.append(f'    <path android:fillColor="{color}" android:fillAlpha="{f2(e[2])}" android:pathData="{e[1]}" />')
        elif e[0] == "stroke":
            out.append(f'    <path android:strokeColor="{color}" android:strokeAlpha="{f2(e[2])}" android:strokeWidth="{f2(e[3])}" android:strokeLineJoin="round" android:pathData="{e[1]}" />')
        elif e[0] == "clip":
            out.append(f'    <group>\n    <clip-path android:pathData="{e[1]}" />')
        else:
            out.append("    </group>")
    return ('<?xml version="1.0" encoding="utf-8"?>\n'
            f'<!-- {comment} Generated from the brand study geometry. -->\n'
            '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
            f'    android:width="{size_w}dp" android:height="{size_h}dp"\n'
            f'    android:viewportWidth="{w}" android:viewportHeight="{h}">\n' + "\n".join(out) + "\n</vector>\n")

if __name__ == "__main__":
    res, out = sys.argv[1], sys.argv[2]
    acc = "#B6F000"
    els, (w, h) = f4()
    open(f"{res}/drawable/ralenti_mark.xml", "w").write(
        vector(els, w, h, acc, 80, 30, "Ralenti logo: a basketball, a football, then the ball slows into a play triangle."))
    open(f"{out}/f4.svg", "w").write(svg(els, w, h, acc))
    # Adaptive icon: 108 viewport, content kept inside the 66 safe circle.
    icon = f5(scale=1.0, dx=22, dy=22)
    open(f"{res}/drawable/ic_launcher_fg.xml", "w").write(
        vector(icon, 108, 108, acc, 108, 108, "Ralenti icon: a football pushing the play triangle."))
    open(f"{res}/drawable/ic_launcher_legacy.xml", "w").write(
        vector(f5(scale=1.3, dx=12.4, dy=12.4), 108, 108, acc, 108, 108, "Ralenti icon, pre-Oreo launchers."))
    open(f"{out}/f5.svg", "w").write(svg(f5(), 64, 64, acc))
    open(f"{res}/drawable/ralenti_icon.xml", "w").write(
        vector(f5(), 64, 64, acc, 32, 32, "Ralenti compact mark (collapsed rail): a football pushing the play triangle."))
