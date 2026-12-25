# Exercise H11 - Part 1: Base
# Global coords: X width 152 (-76..+76), Y depth 125 (-62.5..+62.5), Z up.
# Pivot axis: along Y at (X=0, Z=75).
import os, math, time
from inv_helpers import *

OUT = r"<REPO_ROOT>"
os.makedirs(OUT, exist_ok=True)
IPT = os.path.join(OUT, "part1_base.ipt")

close_all(app, skip_save=True)
doc = new_part(app)
comp = doc.ComponentDefinition
tg_ = app.TransientGeometry
print("Sketch XZ sign check will be handled by negating sketch X (plane XZ maps sketch x -> -X).")


def P(x, y):
    return tg_.CreatePoint2d(mm(x), mm(y))


def gp(sp):
    g = sp.Geometry
    return (g.X * 10.0, g.Y * 10.0)


def merge_loop(ents):
    nE = len(ents)
    for i in range(nE):
        e1, e2 = ents[i], ents[(i + 1) % nE]
        p1s = [e1.StartSketchPoint, e1.EndSketchPoint]
        p2s = [e2.StartSketchPoint, e2.EndSketchPoint]
        best = None
        for a in p1s:
            ga = gp(a)
            for b in p2s:
                gb = gp(b)
                dist = math.hypot(ga[0] - gb[0], ga[1] - gb[1])
                if best is None or dist < best[0]:
                    best = (dist, a, b)
        dist, a, b = best
        if dist > 0.05:
            print(f"   WARN loop gap {dist:.3f} mm at {i}")
        a.Merge(b)


def closed_loop_arcs(sk, pieces):
    ents = []
    for pc in pieces:
        if pc[0] == 'L':
            _, p0, p1 = pc
            e = sk.SketchLines.AddByTwoPoints(P(*p0), P(*p1))
        else:
            _, c, r, a0, sw = pc
            e = sk.SketchArcs.AddByCenterStartSweepAngle(P(*c), mm(r), math.radians(a0), math.radians(sw))
        ents.append(e)
    merge_loop(ents)
    return ents


def rounded_rect_pieces(x1, y1, x2, y2, r):
    return [
        ('L', (x2, y1 + r), (x2, y2 - r)),
        ('A', (x2 - r, y2 - r), r, 0, 90),
        ('L', (x2 - r, y2), (x1 + r, y2)),
        ('A', (x1 + r, y2 - r), r, 90, 90),
        ('L', (x1, y2 - r), (x1, y1 + r)),
        ('A', (x1 + r, y1 + r), r, 180, 90),
        ('L', (x1 + r, y1), (x2 - r, y1)),
        ('A', (x2 - r, y1 + r), r, 270, 90),
    ]


def arc3_piece(p0, p1, p2):
    """Circle arc through 3 points -> ('A', center, r, start_deg, sweep_deg) passing p1."""
    x1, y1 = p0; x2, y2 = p1; x3, y3 = p2
    d = 2 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
    ux = ((x1*x1 + y1*y1) * (y2 - y3) + (x2*x2 + y2*y2) * (y3 - y1) + (x3*x3 + y3*y3) * (y1 - y2)) / d
    uy = ((x1*x1 + y1*y1) * (x3 - x2) + (x2*x2 + y2*y2) * (x1 - x3) + (x3*x3 + y3*y3) * (x2 - x1)) / d
    r = math.hypot(x1 - ux, y1 - uy)
    a0 = math.degrees(math.atan2(y1 - uy, x1 - ux))
    a1 = math.degrees(math.atan2(y2 - uy, x2 - ux))
    a2 = math.degrees(math.atan2(y3 - uy, x3 - ux))
    # choose sweep from a0 to a2 that passes a1
    def norm(a):
        return a % 360.0
    ccw_to_mid = norm(a1 - a0)
    ccw_to_end = norm(a2 - a0)
    if ccw_to_mid < ccw_to_end:
        sw = ccw_to_end
    else:
        sw = -(360.0 - ccw_to_end)
    print(f"   arc3: center=({ux:.3f},{uy:.3f}) r={r:.3f} a0={a0:.1f} sweep={sw:.1f}")
    return ('A', (ux, uy), r, a0, sw)


def status(tag):
    rb = comp.RangeBox
    print(f"[{tag}] bodies={comp.SurfaceBodies.Count} feats={comp.Features.Count} "
          f"RB X {rb.MinPoint.X*10:.2f}..{rb.MaxPoint.X*10:.2f} "
          f"Y {rb.MinPoint.Y*10:.2f}..{rb.MaxPoint.Y*10:.2f} "
          f"Z {rb.MinPoint.Z*10:.2f}..{rb.MaxPoint.Z*10:.2f} "
          f"vol={comp.MassProperties.Volume*1000:.1f} mm3")


def fillet_matching(tag, pred, radius_mm, body_index=1):
    try:
        body = comp.SurfaceBodies.Item(body_index)
        hits = []
        for i in range(1, body.Edges.Count + 1):
            e = body.Edges.Item(i)
            try:
                if pred(e):
                    hits.append(e)
            except Exception:
                pass
        print(f"   fillet {tag}: {len(hits)} edges")
        if hits:
            fillet_constant_mm(comp, hits, radius_mm)
            print(f"   fillet {tag}: OK")
            return True
    except Exception as e:
        print(f"   fillet {tag}: FAIL {str(e)[:120]}")
    return False


# ------------------------------------------------------------------ 1 base plate
sk = add_sketch(comp, "XY", "BasePlate_152x125")
rect_corners_mm(app, sk, -76, -62.5, 76, 62.5)
extrude_mm(comp, sk, 12, "join", "positive")
status("base plate")

# ------------------------------------------------------------------ 2 four raised pads Ø38 x3
wp_pad = offset_workplane(comp, "XY", 12, name="Pad_Plane_Z12")
sk = add_sketch_on_plane(comp, wp_pad, "Pads_D38")
for hx in (-51, 51):
    for hy in (-38, 38):
        circle_mm(app, sk, hx, hy, 38)
extrude_mm(comp, sk, 3, "join", "positive")
status("pads")

# R3 fillet around each pad base (circular edge r=19mm at z=12)
def pad_edge(e):
    try:
        if e.CurveType != 5124:
            return False
        g = e.Geometry
        return abs(g.Radius * 10 - 19.0) < 0.1 and abs(g.Center.Z * 10 - 12.0) < 0.1
    except Exception:
        return False
fillet_matching("pad base R3", pad_edge, 3.0)
status("pads filleted")

# ------------------------------------------------------------------ 3 hub cheeks Ø82 (back -32..-19, front +19..+32)
wp = offset_workplane(comp, "XZ", -32, name="BackCheek_Y-32")
sk = add_sketch_on_plane(comp, wp, "BackCheek_D82")
circle_mm(app, sk, 0, 75, 82)
extrude_mm(comp, sk, 13, "join", "positive")
status("back cheek")

wp = offset_workplane(comp, "XZ", 19, name="FrontCheek_Y+19")
sk = add_sketch_on_plane(comp, wp, "FrontCheek_D82")
circle_mm(app, sk, 0, 75, 82)
extrude_mm(comp, sk, 13, "join", "positive")
status("front cheek")

# ------------------------------------------------------------------ 4 gusset web (Y +-5)
# Global XZ profile -> sketch coords: x_sk = -X, y_sk = Z
global_pts = [(-74, 12), (-29, 104), (0, 75), (40, 51), (53.5, 51), (74, 12)]
pts = [(-x, z) for x, z in global_pts]
sk = add_sketch(comp, "XZ", "Gusset_Web_Y+-5")
closed_loop_arcs(sk, [('L', pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))])
extrude_mm(comp, sk, 10, "join", "symmetric")
status("gusset web")

# ------------------------------------------------------------------ 5 central vertical rib X+-5 (full depth)
sk = add_sketch(comp, "XY", "CentralRib_X+-5")
rect_corners_mm(app, sk, -5, -62.5, 5, 62.5)
extrude_mm(comp, sk, 40, "join", "positive")
status("central rib")

# ------------------------------------------------------------------ 6 bridge lug: rounded rect X -24..57, Y -19..19, Z 51..63
wp = offset_workplane(comp, "XY", 51, name="Bridge_Plane_Z51")
sk = add_sketch_on_plane(comp, wp, "Bridge_Lug")
closed_loop_arcs(sk, rounded_rect_pieces(-24, -19, 57, 19, 6))
extrude_mm(comp, sk, 12, "join", "positive")
status("bridge lug")

# ------------------------------------------------------------------ 7 top-left fin: X -24..-12, Y +-19, top arc
# sketch coords on XZ: x_sk=-X => 24..12 ; profile down to z=96
top_arc = arc3_piece((24, 128.0), (18, 131.0), (12, 132.7))
sk = add_sketch(comp, "XZ", "TopLeft_Fin")
closed_loop_arcs(sk, [
    ('L', (24, 96), (24, 128.0)),
    top_arc,
    ('L', (12, 132.7), (12, 96)),
    ('L', (12, 96), (24, 96)),
])
extrude_mm(comp, sk, 38, "join", "symmetric")
status("top-left fin")

# fillet the four vertical edges of the fin's rounded-in-plan ends R6
def fin_edge(e):
    try:
        if e.CurveType not in (5122, 5123):
            return False
        sp, ep = e.StartVertex.Point, e.StopVertex.Point
        xs, ys, zs = sp.X * 10, sp.Y * 10, sp.Z * 10
        xe, ye, ze = ep.X * 10, ep.Y * 10, ep.Z * 10
        return (abs(xs - xe) < 0.05 and abs(ys - ye) < 0.05 and abs(abs(ys) - 19.0) < 0.2
                and (abs(xs + 24) < 0.2 or abs(xs + 12) < 0.2) and abs(ze - zs) > 10)
    except Exception:
        return False
fillet_matching("fin R6 ends", fin_edge, 6.0)
status("fin filleted")

# R6 fillets on the outer top/bottom edges of the right lug end (X=57, Z=51/63)
def lug_edge(e):
    try:
        if e.CurveType not in (5122, 5123):
            return False
        sp, ep = e.StartVertex.Point, e.StopVertex.Point
        xs, ys, zs = sp.X * 10, sp.Y * 10, sp.Z * 10
        xe, ye, ze = ep.X * 10, ep.Y * 10, ep.Z * 10
        return (abs(xs - 57.0) < 0.2 and abs(xe - 57.0) < 0.2
                and abs(zs - ze) < 0.2 and (abs(zs - 51.0) < 0.2 or abs(zs - 63.0) < 0.2)
                and abs(ye - ys) > 10)
    except Exception:
        return False
fillet_matching("lug outer R6", lug_edge, 6.0)
status("lug filleted")

# ------------------------------------------------------------------ 8 cut Ø58 relief through slot (Y -19..+19)
wp = offset_workplane(comp, "XZ", -19, name="Relief_Plane_Y-19")
sk = add_sketch_on_plane(comp, wp, "Relief_D58")
circle_mm(app, sk, 0, 75, 58)
extrude_mm(comp, sk, 38, "cut", "positive")
status("D58 relief")

# ------------------------------------------------------------------ 9 cheek bores: back Ø22, front Ø28
wp = offset_workplane(comp, "XZ", -32, name="BackHole_Plane_Y-32")
sk = add_sketch_on_plane(comp, wp, "BackHole_D22")
circle_mm(app, sk, 0, 75, 22)
extrude_mm(comp, sk, 13, "cut", "positive")
status("back hole D22")

wp = offset_workplane(comp, "XZ", 19, name="FrontHole_Plane_Y+19")
sk = add_sketch_on_plane(comp, wp, "FrontHole_D28")
circle_mm(app, sk, 0, 75, 28)
extrude_mm(comp, sk, 13, "cut", "positive")
status("front hole D28")

# ------------------------------------------------------------------ 10 mounting holes Ø20 through
sk = add_sketch(comp, "XY", "MountingHoles_D20")
for hx in (-51, 51):
    for hy in (-38, 38):
        circle_mm(app, sk, hx, hy, 20)
extrude_mm(comp, sk, 20, "cut", "positive", through_all=True)
status("mounting holes")

# ------------------------------------------------------------------ 11 try hub OD outer edge R6 fillets
def hub_edge(e):
    try:
        if e.CurveType != 5124:
            return False
        g = e.Geometry
        return abs(g.Radius * 10 - 41.0) < 0.2 and (abs(abs(g.Center.Y * 10) - 32.0) < 0.2)
    except Exception:
        return False
fillet_matching("hub outer R6", hub_edge, 6.0)
status("final")

# hide work features
for i in range(1, comp.WorkPlanes.Count + 1):
    try: comp.WorkPlanes.Item(i).Visible = False
    except Exception: pass
for i in range(1, comp.Sketches.Count + 1):
    try: comp.Sketches.Item(i).Visible = False
    except Exception: pass

# iProperties
try:
    doc.PropertySets.Item("Inventor Summary Information").Item("Title").Value = "Exercise H11 - Part 1 Base"
    doc.PropertySets.Item("Design Tracking Properties").Item("Part Number").Value = "H11-P1-BASE"
except Exception as e:
    print("iProps warn", e)

# views
views = [
    ("base_iso.png", (0.95, -1.0, 0.72), (0, 0, 1), 1500, 1100),
    ("base_iso_front.png", (0.85, 1.0, 0.62), (0, 0, 1), 1500, 1100),
    ("base_front.png", (0.0001, 1.0, 0.12), (0, 0, 1), 1400, 1100),
    ("base_top.png", (0.0001, -0.0001, 1.0), (0, 1, 0), 1400, 1200),
    ("base_right.png", (1.0, 0.0001, 0.12), (0, 0, 1), 1200, 1100),
]
for fn, direction, up, w, h in views:
    try:
        iso_view(app, direction, up=up)
        save_view_image(app, os.path.join(OUT, fn), w, h)
    except Exception as e:
        print("view warn", fn, e)
iso_view(app, (0.95, -1.0, 0.72), (0, 0, 1))
save_doc(doc, IPT)
print("SAVED", IPT)
