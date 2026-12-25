# Exercise H11 - Parts 2, 3, 4, plus standard M22 hex nut and washer
# All cylindrical parts are modeled with their axis along local +Z.
import os, math, time
from inv_helpers import *

OUT = r"<REPO_ROOT>"
os.makedirs(OUT, exist_ok=True)
tg_ = app.TransientGeometry


def P(x, y):
    return tg_.CreatePoint2d(mm(x), mm(y))


def status(comp, tag):
    rb = comp.RangeBox
    print(f"  [{tag}] bodies={comp.SurfaceBodies.Count} feats={comp.Features.Count} "
          f"X {rb.MinPoint.X*10:.2f}..{rb.MaxPoint.X*10:.2f} "
          f"Y {rb.MinPoint.Y*10:.2f}..{rb.MaxPoint.Y*10:.2f} "
          f"Z {rb.MinPoint.Z*10:.2f}..{rb.MaxPoint.Z*10:.2f} "
          f"vol={comp.MassProperties.Volume*1000:.2f} mm3")


def find_edges(comp, pred):
    body = comp.SurfaceBodies.Item(1)
    hits = []
    for i in range(1, body.Edges.Count + 1):
        e = body.Edges.Item(i)
        try:
            if pred(e):
                hits.append(e)
        except Exception:
            pass
    return hits


def fillet_edges(comp, pred, r, tag):
    try:
        hits = find_edges(comp, pred)
        print(f"    fillet {tag}: {len(hits)} edges")
        if hits:
            fillet_constant_mm(comp, hits, r)
            return True
    except Exception as e:
        print(f"    fillet {tag}: FAIL {str(e)[:140]}")
    return False


def chamfer_edges(comp, pred, d, tag):
    try:
        hits = find_edges(comp, pred)
        print(f"    chamfer {tag}: {len(hits)} edges")
        if hits:
            chamfer_mm(comp, hits, d)
            return True
    except Exception as e:
        print(f"    chamfer {tag}: FAIL {str(e)[:140]}")
    return False


def hide_work(comp):
    for i in range(1, comp.WorkPlanes.Count + 1):
        try: comp.WorkPlanes.Item(i).Visible = False
        except Exception: pass
    for i in range(1, comp.Sketches.Count + 1):
        try: comp.Sketches.Item(i).Visible = False
        except Exception: pass


def setup_props(doc, title, partno, desc):
    try:
        doc.PropertySets.Item("Inventor Summary Information").Item("Title").Value = title
        doc.PropertySets.Item("Design Tracking Properties").Item("Part Number").Value = partno
        doc.PropertySets.Item("Design Tracking Properties").Item("Description").Value = desc
    except Exception as e:
        print("    iProps warn", e)


# ============================================================================
# PART 2 - Fulcrum Pin: head Ø45x15, shank Ø28x50, M22x40 (30 thread), total 105
# ============================================================================
print("PART 2 Fulcrum Pin")
close_all(app, skip_save=True)
doc = new_part(app); comp = doc.ComponentDefinition
# head z 0..15
sk = add_sketch(comp, "XY", "Head_D45"); circle_mm(app, sk, 0, 0, 45)
extrude_mm(comp, sk, 15, "join", "positive")
# shank z 15..65
wp = offset_workplane(comp, "XY", 15, name="Shank_Plane_Z15")
sk = add_sketch_on_plane(comp, wp, "Shank_D28"); circle_mm(app, sk, 0, 0, 28)
extrude_mm(comp, sk, 50, "join", "positive")
# M22 section z 65..105 (Ø22) with a 0.6 mm start-of-thread marker groove at z=75..75.6 (Ø21.2)
wp = offset_workplane(comp, "XY", 65, name="Thread_Plane_Z65")
sk = add_sketch_on_plane(comp, wp, "Thread_D22a"); circle_mm(app, sk, 0, 0, 22)
extrude_mm(comp, sk, 10, "join", "positive")
wp = offset_workplane(comp, "XY", 75, name="ThreadMark_Plane_Z75")
sk = add_sketch_on_plane(comp, wp, "ThreadMark_D21.2"); circle_mm(app, sk, 0, 0, 21.2)
extrude_mm(comp, sk, 0.6, "join", "positive")
wp = offset_workplane(comp, "XY", 75.6, name="Thread_Plane_Z75.6")
sk = add_sketch_on_plane(comp, wp, "Thread_D22b"); circle_mm(app, sk, 0, 0, 22)
extrude_mm(comp, sk, 29.4, "join", "positive")
status(comp, "pin blanks")

# R3 on head outer edge (z=0, r=22.5)
def head_outer(e):
    if e.CurveType != 5124: return False
    g = e.Geometry
    return abs(g.Radius * 10 - 22.5) < 0.1 and abs(g.Center.Z * 10) < 0.1
fillet_edges(comp, head_outer, 3.0, "head R3")

# 2 mm x 45 chamfer at pin tip (z=105, r=11)
def tip_edge(e):
    if e.CurveType != 5124: return False
    g = e.Geometry
    return abs(g.Radius * 10 - 11.0) < 0.1 and abs(g.Center.Z * 10 - 105.0) < 0.1
chamfer_edges(comp, tip_edge, 2.0, "tip 2mm")
status(comp, "pin final")
hide_work(comp)
setup_props(doc, "Exercise H11 - Part 2 Fulcrum Pin", "H11-P2-PIN", "Fulcrum pin: head D45x15, shank D28x50, M22x40 (30 thread), L105")
PIN = os.path.join(OUT, "part2_fulcrum_pin.ipt")
iso_view(app, (0.8, -1.0, 0.6)); save_view_image(app, os.path.join(OUT, "part2_pin.png"), 1500, 800)
save_doc(doc, PIN); export_file(app, doc, os.path.join(OUT, "part2_fulcrum_pin.step"))

# ============================================================================
# PART 3 - Bush: OD 35, ID 28, L 36
# ============================================================================
print("PART 3 Bush")
close_all(app, skip_save=True)
doc = new_part(app); comp = doc.ComponentDefinition
sk = add_sketch(comp, "XY", "Bush_OD35"); circle_mm(app, sk, 0, 0, 35)
extrude_mm(comp, sk, 36, "join", "positive")
sk = add_sketch(comp, "XY", "Bush_ID28"); circle_mm(app, sk, 0, 0, 28)
extrude_mm(comp, sk, 36, "cut", "positive", through_all=True)
status(comp, "bush final")
hide_work(comp)
setup_props(doc, "Exercise H11 - Part 3 Bush", "H11-P3-BUSH", "Bush OD35, ID28, L36")
BUSH = os.path.join(OUT, "part3_bush.ipt")
iso_view(app, (0.8, -1.0, 0.6)); save_view_image(app, os.path.join(OUT, "part3_bush.png"), 1200, 800)
save_doc(doc, BUSH); export_file(app, doc, os.path.join(OUT, "part3_bush.step"))

# ============================================================================
# PART 4 - Arm: big boss Ø48/Ø35 x36 at (0,0); small boss Ø32/Ø19 x25 at (125,0);
#          bar 24 wide (Y) x 12 thick (Z), center distance 125
# ============================================================================
print("PART 4 Arm")
close_all(app, skip_save=True)
doc = new_part(app); comp = doc.ComponentDefinition
# big boss Ø48 symmetric 36 about z=0
sk = add_sketch(comp, "XY", "BigBoss_D48"); circle_mm(app, sk, 0, 0, 48)
extrude_mm(comp, sk, 36, "join", "symmetric")
# small boss Ø32 symmetric 25
sk = add_sketch(comp, "XY", "SmallBoss_D32"); circle_mm(app, sk, 125, 0, 32)
extrude_mm(comp, sk, 25, "join", "symmetric")
# connecting bar 24 wide in Y, 12 thick in Z, spanning centers
sk = add_sketch(comp, "XY", "ArmBar_24x12"); rect_corners_mm(app, sk, 0, -12, 125, 12)
extrude_mm(comp, sk, 12, "join", "symmetric")
status(comp, "arm blanks")
# bores
sk = add_sketch(comp, "XY", "BigBore_D35"); circle_mm(app, sk, 0, 0, 35)
extrude_mm(comp, sk, 36, "cut", "symmetric", through_all=True)
sk = add_sketch(comp, "XY", "SmallBore_D19"); circle_mm(app, sk, 125, 0, 19)
extrude_mm(comp, sk, 25, "cut", "symmetric", through_all=True)
status(comp, "arm bored")
# optional R3 fillets on bar-to-boss junction lines (edges at y=+-12 z=+-6 around bosses)
# (keep sharp if not trivially selectable)
hide_work(comp)
setup_props(doc, "Exercise H11 - Part 4 Arm", "H11-P4-ARM", "Rocker arm: D48/D35x36 + D32/D19x25, c/c 125, web 24x12")
ARM = os.path.join(OUT, "part4_arm.ipt")
iso_view(app, (0.5, -1.0, 0.8)); save_view_image(app, os.path.join(OUT, "part4_arm_iso.png"), 1500, 900)
iso_view(app, (0.0001, -0.0001, 1.0), up=(0, 1, 0)); save_view_image(app, os.path.join(OUT, "part4_arm_top.png"), 1500, 800)
save_doc(doc, ARM); export_file(app, doc, os.path.join(OUT, "part4_arm.step"))

# ============================================================================
# M22 WASHER (ISO 7089): OD 39, ID 23, thickness 3
# ============================================================================
print("M22 Washer")
close_all(app, skip_save=True)
doc = new_part(app); comp = doc.ComponentDefinition
sk = add_sketch(comp, "XY", "Washer_OD39"); circle_mm(app, sk, 0, 0, 39)
extrude_mm(comp, sk, 3, "join", "positive")
sk = add_sketch(comp, "XY", "Washer_ID23"); circle_mm(app, sk, 0, 0, 23)
extrude_mm(comp, sk, 3, "cut", "positive", through_all=True)
status(comp, "washer final")
hide_work(comp)
setup_props(doc, "M22 Washer ISO 7089", "ISO7089-M22", "Plain washer M22: OD39, ID23, t3")
WASHER = os.path.join(OUT, "m22_washer.ipt")
iso_view(app, (0.8, -1.0, 0.7)); save_view_image(app, os.path.join(OUT, "m22_washer.png"), 1200, 800)
save_doc(doc, WASHER)

# ============================================================================
# M22 HEX NUT (ISO 4032 style): across flats 34, height 18, bore 22.2
# ============================================================================
print("M22 Hex Nut")
close_all(app, skip_save=True)
doc = new_part(app); comp = doc.ComponentDefinition
R = 34.0 / math.sqrt(3.0)          # circumradius for 34 across flats
pts = [(R * math.cos(math.radians(60 * k)), R * math.sin(math.radians(60 * k))) for k in range(6)]
sk = add_sketch(comp, "XY", "Nut_Hex_AF34")
closed = polyline_mm  # not closed via endpoints; use explicit connected loop below
first = sk.SketchLines.AddByTwoPoints(P(*pts[0]), P(*pts[1]))
prev = first
for k in range(2, 6):
    prev = sk.SketchLines.AddByTwoPoints(prev.EndSketchPoint, P(*pts[k]))
sk.SketchLines.AddByTwoPoints(prev.EndSketchPoint, first.StartSketchPoint)
extrude_mm(comp, sk, 18, "join", "positive")
# chamfer hex top/bottom perimeter edges 2 mm
def hex_perim(e):
    if e.CurveType not in (5122, 5123): return False
    sp, ep = e.StartVertex.Point, e.StopVertex.Point
    zs, ze = sp.Z * 10, ep.Z * 10
    if abs(zs - ze) > 0.05: return False
    if abs(zs) > 0.1 and abs(zs - 18.0) > 0.1: return False
    r1 = math.hypot(sp.X * 10, sp.Y * 10); r2 = math.hypot(ep.X * 10, ep.Y * 10)
    return abs(r1 - R) < 0.2 and abs(r2 - R) < 0.2
chamfer_edges(comp, hex_perim, 2.0, "hex chamfer 2mm")
# bore 22.2 clearance
sk = add_sketch(comp, "XY", "Nut_Bore_D22.2"); circle_mm(app, sk, 0, 0, 22.2)
extrude_mm(comp, sk, 18, "cut", "positive", through_all=True)
status(comp, "nut final")
hide_work(comp)
setup_props(doc, "M22 Hex Nut ISO 4032", "ISO4032-M22", "Hex nut M22: AF34, h18, bore 22.2")
NUT = os.path.join(OUT, "m22_hex_nut.ipt")
iso_view(app, (0.8, -1.0, 0.7)); save_view_image(app, os.path.join(OUT, "m22_nut.png"), 1200, 800)
save_doc(doc, NUT)

print("ALL PARTS DONE")
print("FILES:", PIN, BUSH, ARM, WASHER, NUT, sep="\n  ")
