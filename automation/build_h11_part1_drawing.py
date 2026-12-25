# Exercise H11 - Part 1 Base dimensioned detail drawing
import os, time, math
import pymupdf
from inv_helpers import *

TEMPLATE = r"C:\Users\Public\Documents\Autodesk\Inventor 2027\Templates\en-US\Metric\ISO.idw"
OUT = r"<REPO_ROOT>"
P2 = lambda x, y: app.TransientGeometry.CreatePoint2d(x, y)
HLR = C.kHiddenLineDrawingViewStyle
SH = C.kShadedDrawingViewStyle


def add_view(sheet, doc, cx, cy, scale, orient, style=HLR):
    v = sheet.DrawingViews.AddBaseView(doc, P2(cx, cy), scale, orient, style, "", None, None)
    time.sleep(0.7)
    return v


def lines_of(v):
    out = []
    dc = v.DrawingCurves
    for i in range(1, dc.Count + 1):
        c = dc.Item(i)
        if c.CurveType not in (5123, 5128): continue
        try:
            sp, ep = c.StartPoint, c.EndPoint
            if sp is not None and ep is not None: out.append(c)
        except Exception: pass
    return out


def find_vline(v, x, y_lo, y_hi, tol=0.06):
    for c in lines_of(v):
        sp, ep = c.StartPoint, c.EndPoint
        if abs(sp.X - ep.X) < 0.03 and abs(sp.X - x) < tol:
            lo, hi = sorted((sp.Y, ep.Y))
            if lo <= y_lo + tol and hi >= y_hi - tol: return c
    raise LookupError(f"vline x={x:.3f} y={y_lo:.3f}..{y_hi:.3f}")


def find_hline(v, y, x_lo, x_hi, tol=0.06):
    for c in lines_of(v):
        sp, ep = c.StartPoint, c.EndPoint
        if abs(sp.Y - ep.Y) < 0.03 and abs(sp.Y - y) < tol:
            lo, hi = sorted((sp.X, ep.X))
            if lo <= x_lo + tol and hi >= x_hi - tol: return c
    raise LookupError(f"hline y={y:.3f} x={x_lo:.3f}..{x_hi:.3f}")


def circles_of(v):
    out = []
    dc = v.DrawingCurves
    for i in range(1, dc.Count + 1):
        c = dc.Item(i)
        if c.CurveType == 5124:
            try:
                cp = c.CenterPoint
                r = c.Segments.Item(1).Geometry.Radius
                out.append((r, cp.X, cp.Y, c))
            except Exception: pass
    return out


def arcs_of(v):
    out = []
    dc = v.DrawingCurves
    for i in range(1, dc.Count + 1):
        c = dc.Item(i)
        if c.CurveType == 5125 and c.StartPoint is not None:
            try:
                cp = c.CenterPoint; sp = c.StartPoint
                r = math.hypot(sp.X - cp.X, sp.Y - cp.Y)
                out.append((r, cp.X, cp.Y, c))
            except Exception: pass
    return out


def find_circle(v, cx, cy, r, tol=0.08):
    cands = circles_of(v)
    best = None
    for rr, x, y, c in cands:
        d = abs(x - cx) + abs(y - cy) + abs(rr - r)
        if best is None or d < best[0]: best = (d, rr, x, y, c)
        if abs(x - cx) < tol and abs(y - cy) < tol and abs(rr - r) < 0.08: return c
    raise LookupError(f"circle ({cx:.3f},{cy:.3f},r{r:.3f}); cands={[(round(a,3),round(b,3),round(c,3)) for a,b,c,_ in cands][:20]}")


def find_arc(v, cx, cy, r, tol=0.08):
    cands = arcs_of(v)
    for rr, x, y, c in cands:
        if abs(x - cx) < tol and abs(y - cy) < tol and abs(rr - r) < 0.08:
            return c
    raise LookupError(f"arc ({cx:.3f},{cy:.3f},r{r:.3f}); cands={[(round(a,3),round(b,3),round(c,3)) for a,b,c,_ in cands][:20]}")


def find_pc(v, cx, cy, tol=0.06):
    dc = v.DrawingCurves
    for i in range(1, dc.Count + 1):
        c = dc.Item(i)
        if c.CurveType != 5124: continue
        try:
            cp = c.CenterPoint
            if abs(cp.X - cx) < tol and abs(cp.Y - cy) < tol: return c
        except Exception:
            pass
    raise LookupError(f"circle center ({cx:.3f},{cy:.3f})")


def add_dim(tag, call, dims):
    try:
        dm = call(); dm.Precision = 41729; dims.append((tag, dm)); return dm
    except Exception as e:
        print(f"  DIM FAIL {tag}: {str(e)[:140]}")
        return None


def export_drawing(d, name):
    idw = os.path.join(OUT, name + ".idw"); pdf = os.path.join(OUT, name + ".pdf"); png = os.path.join(OUT, name + ".png")
    save_doc(d, idw); export_file(app, d, pdf)
    doc = pymupdf.open(pdf); doc[0].get_pixmap(dpi=120).save(png); doc.close()
    print("  SAVED", idw, "|", pdf, "|", png)


print("=== PART 1 DRAWING ===")
close_all(app, skip_save=True)
doc = open_doc(app, os.path.join(OUT, "part1_base.ipt"), True)
iso_view(app, (0.95, -1.0, 0.72), (0, 0, 1)); doc.Save()
d = new_drawing(app, TEMPLATE); s = d.Sheets.Item(1)
for ps_name, pairs in [
    ("Inventor Summary Information", {"Title": "Exercise H11 - Part 1 Base", "Author": "OpenCode / Inventor 2027"}),
    ("Design Tracking Properties", {"Part Number": "H11-P1-BASE", "Description": "Base detail drawing"}),
]:
    try:
        ps = d.PropertySets.Item(ps_name)
        for k, v in pairs.items(): ps.Item(k).Value = v
    except Exception as e: print("iProps warn", e)
gi = s.CreateGeometryIntent; gd = s.DrawingDimensions.GeneralDimensions
KH, KV = C.kHorizontalDimensionType, C.kVerticalDimensionType
SC = 0.75; cx = 11.2; cy_t = 21.8; cy_f = 10.0; ZMID = 132.7 / 2.0
VT = add_view(s, doc, cx, cy_t, SC, C.kDefaultViewOrientation, HLR)
VF = add_view(s, doc, cx, cy_f, SC, C.kBottomViewOrientation, HLR)
iso = add_view(s, doc, 33.3, 22.55, 0.36, C.kCurrentViewOrientation, SH)
print("views top", VT.Width, VT.Height, "| front", VF.Width, VF.Height, "| iso", iso.Width, iso.Height)
dims = []

def X(x): return cx + x * SC / 10.0
def YT(y): return cy_t + y * SC / 10.0
def YF(z): return cy_f + (z - ZMID) * SC / 10.0
k = SC / 10.0

# top view lookups
vx_l = find_vline(VT, X(-76), YT(-58), YT(58))
vx_r = find_vline(VT, X(76), YT(-58), YT(58))
vx_rib_l = find_vline(VT, X(-5), YT(-60), YT(-34))
vx_rib_r = find_vline(VT, X(5), YT(-60), YT(-34))

def h_either(v, cyc, off, xlo, xhi):
    try: return find_hline(v, cyc + off, xlo, xhi)
    except Exception: return find_hline(v, cyc - off, xlo, xhi)

h125_a = h_either(VT, cy_t, 62.5 * k, X(-76), X(-60))
h125_b = h_either(VT, cy_t, -62.5 * k, X(-76), X(-60))
h125_pair = sorted([h125_a, h125_b], key=lambda c: c.StartPoint.Y)
h64_top = find_pc(VT, cx, YT(32)); h64_bot = find_pc(VT, cx, YT(-32))
h38_top = find_hline(VT, YT(19), X(-30), X(-20))
h38_bot = find_hline(VT, YT(-19), X(-30), X(-20))

cands = circles_of(VT)
holes = [(x, y, c) for r, x, y, c in cands if abs(r - 10.0 * k) < 0.05]
pads = [(x, y, c) for r, x, y, c in cands if abs(r - 19.0 * k) < 0.05]
print("top holes:", [(round(x, 2), round(y, 2)) for x, y, _ in holes], "pads:", [(round(x, 2), round(y, 2)) for x, y, _ in pads])

def hole_at(sx):
    hs = sorted([h for h in holes if abs(h[0] - sx) < 0.08], key=lambda h: -h[1])
    if not hs: raise LookupError("no hole at x=%.3f" % sx)
    return hs[0]
h_lt = hole_at(X(-51)); h_rt = hole_at(X(51))
h_lb = [h for h in holes if abs(h[0] - X(-51)) < 0.08 and abs(h[1] - h_lt[1]) > 1.0][0]
h_rb = [h for h in holes if abs(h[0] - X(51)) < 0.08 and abs(h[1] - h_rt[1]) > 1.0][0]

add_dim("152", lambda: gd.AddLinear(P2(cx, 16.25), gi(vx_l), gi(vx_r), KH), dims)
add_dim("102", lambda: gd.AddLinear(P2(cx, YT(65.0)), gi(h_lt[2], C.kCenterPointIntent), gi(h_rt[2], C.kCenterPointIntent), KH), dims)
add_dim("76", lambda: gd.AddLinear(P2(X(-92), cy_t), gi(h_lt[2], C.kCenterPointIntent), gi(h_lb[2], C.kCenterPointIntent), KV), dims)
add_dim("125", lambda: gd.AddLinear(P2(X(-106), cy_t), gi(h125_pair[1]), gi(h125_pair[0]), KV), dims)
add_dim("38", lambda: gd.AddLinear(P2(X(92), cy_t), gi(h38_top), gi(h38_bot), KV), dims)
add_dim("64", lambda: gd.AddLinear(P2(X(108), cy_t), gi(h64_top, C.kCenterPointIntent), gi(h64_bot, C.kCenterPointIntent), KV), dims)
add_dim("10_rib", lambda: gd.AddLinear(P2(cx, 16.85), gi(vx_rib_l), gi(vx_rib_r), KH), dims)

# front view lookups
try:
    vf_l = find_vline(VF, X(-76), YF(0), YF(10)); vf_r = find_vline(VF, X(76), YF(0), YF(10))
except Exception as e:
    print("  base edge vline issue:", e); vf_l = vf_r = None
hf_base = find_hline(VF, YF(0), X(-70), X(70))
hf_top12a = find_hline(VF, YF(12), X(-74), X(-5))
cxh = X(0); cyh = YF(75)
hub_c = find_circle(VF, cxh, cyh, 14.0 * k)      # Ø28 hole circle -> same centre as hub axis
hub_arc = find_arc(VF, cxh, cyh, 41.0 * k)       # Ø82 outer arc
h_lug_t = find_hline(VF, YF(63), X(41), X(50))
h_lug_b = find_hline(VF, YF(51), X(40), X(50))

add_dim("12_plate", lambda: gd.AddLinear(P2(X(-88), YF(6)), gi(hf_base), gi(hf_top12a), KV), dims)
add_dim("75", lambda: gd.AddLinear(P2(X(95), YF(37.5)), gi(hf_base), gi(hub_c, C.kCenterPointIntent), KV), dims)
add_dim("12_lug_t", lambda: gd.AddLinear(P2(X(75), YF(69)), gi(hub_c, C.kCenterPointIntent), gi(h_lug_t), KV), dims)
add_dim("12_lug_b", lambda: gd.AddLinear(P2(X(75), YF(57)), gi(h_lug_t), gi(h_lug_b), KV), dims)
if vf_l is not None:
    add_dim("76_L", lambda: gd.AddLinear(P2(X(-38), 4.25), gi(vf_l), gi(hub_c, C.kCenterPointIntent), KH), dims)
    add_dim("76_R", lambda: gd.AddLinear(P2(X(38), 4.25), gi(hub_c, C.kCenterPointIntent), gi(vf_r), KH), dims)
add_dim("D82", lambda: gd.AddDiameter(P2(X(49), YF(75)), gi(hub_arc)), dims)
try:
    pad_t_c = find_pc(VF, X(-51), YF(15))
    add_dim("3_pad", lambda: gd.AddLinear(P2(X(-25), YF(13.5)), gi(hf_top12a), gi(pad_t_c, C.kCenterPointIntent), KV), dims)
except Exception as e:
    print("  3_pad skip:", str(e)[:90])
for tag, dm in dims: print("  DIM", tag, repr(dm.Text.Text))

gn = s.DrawingNotes.GeneralNotes
gn.AddFitted(P2(2.2, 28.35), "<StyleOverride FontSize='0.48'>PART 1 — BASE  (H11-P1-BASE)</StyleOverride>")
gn.AddFitted(P2(2.2, 27.80), "<StyleOverride FontSize='0.27'>DETAIL DRAWING  ·  SCALE 0.75:1  ·  ALL DIMENSIONS IN mm  ·  UNSPECIFIED RADII R3</StyleOverride>")
feat = (
    "FEATURE / DIMENSION SUMMARY:\n"
    "• PLATE 152 x 125 x 12, FOUR MOUNTING HOLES Ø20 THRU.\n"
    "• HOLE PITCH 102 x 76 AT (±51, ±38) FROM CENTRE.\n"
    "• 4 RAISED PADS Ø38 x 3 HIGH (TOP Z=15), R3 BASE FILLET.\n"
    "• SPLIT HUB Ø82 x 64 LONG (Y ±32), AXIS AT Z=75:\n"
    "   FRONT CHEEK (+Y) 13 THK, BORE Ø28;\n"
    "   REAR CHEEK (-Y) 13 THK, BORE Ø22;\n"
    "   CENTRAL SLOT WIDTH 38, Ø58 RELIEF CAVITY.\n"
    "• RIGHT BRIDGE LUG: WIDTH 38, Z 51..63 (12/12 FROM AXIS),\n"
    "   EXTENDS TO X=+57; OUTER EDGE FILLETS R6.\n"
    "• TOP-LEFT FIN: 12 THK, 38 LONG, R6 ROUNDED ENDS, TOP Z=132.7.\n"
    "• GUSSET WEB 10 THK (Y ±5); CENTRAL RIB 10 THK (X ±5).\n"
    "• HUB OUTER END FILLETS R6. ALL UNSPECIFIED ROUNDS R3."
)
gn.AddFitted(P2(24.7, 18.2), feat)
gn.AddFitted(P2(5.6, 15.25), "<StyleOverride FontSize='0.26'>PLAN VIEW (0.75:1)</StyleOverride>")
gn.AddFitted(P2(7.4, 4.25), "<StyleOverride FontSize='0.26'>FRONT ELEVATION (0.75:1)</StyleOverride>")
gn.AddFitted(P2(30.8, 18.85), "<StyleOverride FontSize='0.26'>ISOMETRIC VIEW (0.36:1)</StyleOverride>")
export_drawing(d, "part1_base_drawing")
