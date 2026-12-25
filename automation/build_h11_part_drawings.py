# Exercise H11 - individual dimensioned part drawings (Part 2, Part 3, Part 4, M22 hardware)
import os, time, math
import pymupdf
from inv_helpers import *

TEMPLATE = r"C:\Users\Public\Documents\Autodesk\Inventor 2027\Templates\en-US\Metric\ISO.idw"
OUT = r"<REPO_ROOT>"
TMP = r"<USERPROFILE>\AppData\Local\Temp\opencode\h11"
os.makedirs(TMP, exist_ok=True)
P2 = lambda x, y: app.TransientGeometry.CreatePoint2d(x, y)
HLR = C.kHiddenLineDrawingViewStyle
HLR0 = C.kHiddenLineRemovedDrawingViewStyle
SH = C.kShadedDrawingViewStyle


def new_dwg(title, partno, desc):
    d = new_drawing(app, TEMPLATE)
    s = d.Sheets.Item(1)
    for ps_name, pairs in [
        ("Inventor Summary Information", {"Title": title, "Author": "OpenCode / Inventor 2027"}),
        ("Design Tracking Properties", {"Part Number": partno, "Description": desc}),
    ]:
        try:
            ps = d.PropertySets.Item(ps_name)
            for k, v in pairs.items():
                ps.Item(k).Value = v
        except Exception as e:
            print("  iProps warn", e)
    return d, s


def add_view(sheet, doc, cx, cy, scale, orient, style=HLR):
    v = sheet.DrawingViews.AddBaseView(doc, P2(cx, cy), scale, orient, style, "", None, None)
    time.sleep(0.7)
    return v


def lines_of(v):
    out = []
    dc = v.DrawingCurves
    for i in range(1, dc.Count + 1):
        c = dc.Item(i)
        if c.CurveType not in (5123, 5128):
            continue
        try:
            sp, ep = c.StartPoint, c.EndPoint
            if sp is not None and ep is not None:
                out.append(c)
        except Exception:
            pass
    return out


def find_vline(v, x, y_lo, y_hi, tol=0.06):
    for c in lines_of(v):
        sp, ep = c.StartPoint, c.EndPoint
        if abs(sp.X - ep.X) < 0.03 and abs(sp.X - x) < tol:
            lo, hi = sorted((sp.Y, ep.Y))
            if lo <= y_lo + tol and hi >= y_hi - tol:
                return c
    raise LookupError(f"vline x={x} y={y_lo}..{y_hi}")


def find_hline(v, y, x_lo, x_hi, tol=0.06):
    for c in lines_of(v):
        sp, ep = c.StartPoint, c.EndPoint
        if abs(sp.Y - ep.Y) < 0.03 and abs(sp.Y - y) < tol:
            lo, hi = sorted((sp.X, ep.X))
            if lo <= x_lo + tol and hi >= x_hi - tol:
                return c
    raise LookupError(f"hline y={y} x={x_lo}..{x_hi}")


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
            except Exception:
                pass
    return out


def find_circle(v, cx, cy, r, tol=0.06):
    best = None
    for rr, x, y, c in circles_of(v):
        d = abs(x - cx) + abs(y - cy) + abs(rr - r)
        if best is None or d < best[0]:
            best = (d, rr, x, y, c)
        if abs(x - cx) < tol and abs(y - cy) < tol and abs(rr - r) < tol:
            return c
    if best and best[0] < 0.35:
        print(f"    circle fallback near ({cx},{cy},r{r}) -> ({best[2]:.3f},{best[3]:.3f},r{best[1]:.3f})")
        return best[4]
    raise LookupError(f"circle ({cx},{cy},r{r}) not found; candidates={[(round(a,2),round(b,2),round(c,2)) for a,b,c,_ in out_candidates(v)]}")


def out_candidates(v):
    return circles_of(v)


def find_pc(v, cx, cy, tol=0.06):
    """Find a projected circle (including edge-on circles that draw as straight lines in HLR)
    by its CenterPoint in sheet coordinates."""
    dc = v.DrawingCurves
    for i in range(1, dc.Count + 1):
        c = dc.Item(i)
        if c.CurveType != 5124:
            continue
        try:
            cp = c.CenterPoint
            if abs(cp.X - cx) < tol and abs(cp.Y - cy) < tol:
                return c
        except Exception:
            pass
    raise LookupError(f"projected circle center ({cx:.3f},{cy:.3f}) not found")


def arcs_of(v):
    out = []
    dc = v.DrawingCurves
    for i in range(1, dc.Count + 1):
        c = dc.Item(i)
        if c.CurveType == 5125 and c.StartPoint is not None:
            try:
                cp = c.CenterPoint
                sp = c.StartPoint
                r = math.hypot(sp.X - cp.X, sp.Y - cp.Y)
                out.append((r, cp.X, cp.Y, c))
            except Exception:
                pass
    return out


def set_dims(sheet, dims, log_prefix=""):
    for tag, dm in dims:
        print(f"  {log_prefix}DIM {tag}: '{dm.Text.Text}'")


def export_drawing(d, name):
    idw = os.path.join(OUT, name + ".idw")
    pdf = os.path.join(OUT, name + ".pdf")
    png = os.path.join(OUT, name + ".png")
    save_doc(d, idw)
    export_file(app, d, pdf)
    doc = pymupdf.open(pdf)
    doc[0].get_pixmap(dpi=120).save(png)
    doc.close()
    print("  SAVED", idw, "|", pdf, "|", png)


def add_dim(tag, call, dims):
    try:
        dm = call()
        dm.Precision = 41729
        dims.append((tag, dm))
        return dm
    except Exception as e:
        print(f"  DIM FAIL {tag}: {str(e)[:140]}")
        return None


def override_text(dm, txt):
    if dm is None:
        return
    try:
        dm.HideValue = True
        dm.Text.FormattedText = txt
        print(f"    -> '{dm.Text.Text}'")
    except Exception as e:
        print("    override warn:", str(e)[:100])


# ============================================================================
# PART 2 - FULCRUM PIN
# ============================================================================
def draw_part2():
    print("\n=== PART 2 DRAWING ===")
    close_all(app, skip_save=True)
    doc = open_doc(app, os.path.join(OUT, "part2_fulcrum_pin.ipt"), True)
    # saved camera already iso; make sure
    iso_view(app, (0.8, -1.0, 0.6), (0, 0, 1)); doc.Save()
    d, s = new_dwg("Exercise H11 - Part 2 Fulcrum Pin", "H11-P2-PIN", "Fulcrum pin detail drawing")
    gi = s.CreateGeometryIntent
    gd = s.DrawingDimensions.GeneralDimensions
    KH, KV = C.kHorizontalDimensionType, C.kVerticalDimensionType
    SC = 1.5; cx, cy = 15.5, 17.0
    V = add_view(s, doc, cx, cy, SC, C.kLeftViewOrientation, HLR)
    iso = add_view(s, doc, 35.0, 17.5, 0.55, C.kCurrentViewOrientation, SH)
    print("  view ext", V.Position.X, V.Position.Y, V.Width, V.Height, "iso", iso.Width, iso.Height)
    dims = []

    def X(z): return cx + (z - 52.5) * SC / 10.0
    def Y(v): return cy + v * SC / 10.0

    # In this orthographic view the cylindrical silhouette edges appear as edge-on circles
    # whose CenterPoint lies on the axis at the corresponding Z station.
    c_head_l = find_pc(V, X(0), cy)
    c_head_r = find_pc(V, X(15), cy)
    c_step = find_pc(V, X(65), cy)
    c_mark = find_pc(V, X(75), cy)
    c_tip = find_pc(V, X(105), cy)
    h_head_t = find_hline(V, Y(22.5), X(4), X(14))
    h_head_b = find_hline(V, Y(-22.5), X(4), X(14))
    h_shank_t = find_hline(V, Y(14), X(17), X(60))
    h_shank_b = find_hline(V, Y(-14), X(17), X(60))
    h_thr_t = find_hline(V, Y(11), X(80), X(102))
    h_thr_b = find_hline(V, Y(-11), X(80), X(102))

    dm = add_dim("105", lambda: gd.AddLinear(P2(15.5, 10.8), gi(c_head_l, C.kCenterPointIntent), gi(c_tip, C.kCenterPointIntent), KH), dims)
    dm = add_dim("90", lambda: gd.AddLinear(P2(16.8, 11.6), gi(c_head_r, C.kCenterPointIntent), gi(c_tip, C.kCenterPointIntent), KH), dims)
    dm = add_dim("40", lambda: gd.AddLinear(P2(20.3, 12.4), gi(c_step, C.kCenterPointIntent), gi(c_tip, C.kCenterPointIntent), KH), dims)
    dm = add_dim("30", lambda: gd.AddLinear(P2(21.2, 13.15), gi(c_mark, C.kCenterPointIntent), gi(c_tip, C.kCenterPointIntent), KH), dims)
    dm = add_dim("D45", lambda: gd.AddLinear(P2(6.2, 17.0), gi(h_head_t), gi(h_head_b), KV), dims); override_text(dm, "Ø45")
    dm = add_dim("D28", lambda: gd.AddLinear(P2(13.2, 17.0), gi(h_shank_t), gi(h_shank_b), KV), dims); override_text(dm, "Ø28")
    dm = add_dim("M22", lambda: gd.AddLinear(P2(20.9, 17.0), gi(h_thr_t), gi(h_thr_b), KV), dims); override_text(dm, "M22")
    # R3 on nearest small arc
    try:
        arcs = [a for a in arcs_of(V) if a[0] < 0.8]
        if arcs:
            r, ax, ay, ac = arcs[0]
            dm = add_dim("R3", lambda: gd.AddRadius(P2(6.9, 21.2), gi(ac)), dims)
    except Exception as e:
        print("  R3 skip", str(e)[:100])
    set_dims(s, dims)

    gn = s.DrawingNotes.GeneralNotes
    gn.AddFitted(P2(2.2, 28.15), "<StyleOverride FontSize='0.48'>PART 2 — FULCRUM PIN  (H11-P2-PIN)</StyleOverride>")
    gn.AddFitted(P2(2.2, 27.55), "<StyleOverride FontSize='0.27'>DETAIL DRAWING  ·  SCALE 1.5:1  ·  ALL DIMENSIONS IN mm</StyleOverride>")
    notes = (
        "SPECIFICATION:\n"
        "• HEAD Ø45 x 15, OUTER EDGE R3.\n"
        "• SHANK Ø28 x 50.\n"
        "• THREAD SECTION M22 x 40 (30 FULL THREAD TO TIP).\n"
        "• TIP CHAMFER 2 x 45°.\n"
        "• OVERALL L105. MATERIAL: STEEL, CLASS 8.8 OR EQUIV.\n"
        "• THREADS SHOWN SIMPLIFIED IN SOLID MODEL (M22 x 2.5)."
    )
    gn.AddFitted(P2(25.0, 12.8), notes)
    gn.AddFitted(P2(12.0, 9.65), "<StyleOverride FontSize='0.26'>ELEVATION (1.5:1)</StyleOverride>")
    gn.AddFitted(P2(32.6, 13.6), "<StyleOverride FontSize='0.26'>ISOMETRIC VIEW</StyleOverride>")
    export_drawing(d, "part2_fulcrum_pin_drawing")


# ============================================================================
# PART 3 - BUSH
# ============================================================================
def draw_part3():
    print("\n=== PART 3 DRAWING ===")
    close_all(app, skip_save=True)
    doc = open_doc(app, os.path.join(OUT, "part3_bush.ipt"), True)
    iso_view(app, (0.8, -1.0, 0.6), (0, 0, 1)); doc.Save()
    d, s = new_dwg("Exercise H11 - Part 3 Bush", "H11-P3-BUSH", "Bush detail drawing")
    gi = s.CreateGeometryIntent; gd = s.DrawingDimensions.GeneralDimensions
    KH, KV = C.kHorizontalDimensionType, C.kVerticalDimensionType
    SC = 2.5; cx, cy = 13.5, 16.5
    V = add_view(s, doc, cx, cy, SC, C.kLeftViewOrientation, HLR)
    iso = add_view(s, doc, 32.0, 17.5, 0.75, C.kCurrentViewOrientation, SH)
    print("  view ext", V.Position.X, V.Position.Y, V.Width, V.Height, "iso", iso.Width, iso.Height)
    dims = []
    def X(z): return cx + (z - 18.0) * SC / 10.0
    def Y(r): return cy + r * SC / 10.0
    c_l = find_pc(V, X(0), cy)
    c_r = find_pc(V, X(36), cy)
    h_ot = find_hline(V, Y(17.5), X(1), X(35))
    h_ob = find_hline(V, Y(-17.5), X(1), X(35))
    h_it = find_hline(V, Y(14.0), X(1), X(35))
    h_ib = find_hline(V, Y(-14.0), X(1), X(35))
    add_dim("36", lambda: gd.AddLinear(P2(13.5, 10.6), gi(c_l, C.kCenterPointIntent), gi(c_r, C.kCenterPointIntent), KH), dims)
    dm = add_dim("D35", lambda: gd.AddLinear(P2(7.3, 16.5), gi(h_ot), gi(h_ob), KV), dims); override_text(dm, "Ø35")
    dm = add_dim("D28", lambda: gd.AddLinear(P2(19.7, 16.5), gi(h_it), gi(h_ib), KV), dims); override_text(dm, "Ø28")
    set_dims(s, dims)
    gn = s.DrawingNotes.GeneralNotes
    gn.AddFitted(P2(2.2, 28.15), "<StyleOverride FontSize='0.48'>PART 3 — BUSH  (H11-P3-BUSH)</StyleOverride>")
    gn.AddFitted(P2(2.2, 27.55), "<StyleOverride FontSize='0.27'>DETAIL DRAWING  ·  SCALE 2.5:1  ·  ALL DIMENSIONS IN mm</StyleOverride>")
    notes = (
        "SPECIFICATION:\n"
        "• SLEEVE BUSH: OD Ø35, ID Ø28, LENGTH 36.\n"
        "• CONCENTRICITY / FIT: ID Ø28 SLIDING FIT ON FULCRUM PIN.\n"
        "• OD Ø35 PRESS / CLOSE FIT IN ARM BIG BOSS (BORE Ø35 x 36).\n"
        "• MATERIAL: BRONZE / BEARING BRONZE OR PER SPECIFICATION.\n"
        "• DEBURR BOTH ENDS; BREAK SHARP EDGES 0.5 x 45°."
    )
    gn.AddFitted(P2(25.0, 12.5), notes)
    gn.AddFitted(P2(9.8, 9.55), "<StyleOverride FontSize='0.26'>ELEVATION (2.5:1) — HIDDEN BORE LINES</StyleOverride>")
    gn.AddFitted(P2(29.5, 13.4), "<StyleOverride FontSize='0.26'>ISOMETRIC VIEW</StyleOverride>")
    export_drawing(d, "part3_bush_drawing")


# ============================================================================
# PART 4 - ARM
# ============================================================================
def draw_part4():
    print("\n=== PART 4 DRAWING ===")
    close_all(app, skip_save=True)
    doc = open_doc(app, os.path.join(OUT, "part4_arm.ipt"), True)
    iso_view(app, (0.55, -1.0, 0.75), (0, 0, 1)); doc.Save()
    d, s = new_dwg("Exercise H11 - Part 4 Arm", "H11-P4-ARM", "Rocker arm detail drawing")
    gi = s.CreateGeometryIntent; gd = s.DrawingDimensions.GeneralDimensions
    KH, KV = C.kHorizontalDimensionType, C.kVerticalDimensionType
    SC = 1.1
    cx = 15.5
    cy_t = 22.0
    cy_s = 11.8
    VT = add_view(s, doc, cx, cy_t, SC, C.kDefaultViewOrientation, HLR)
    VS = add_view(s, doc, cx, cy_s, SC, C.kBottomViewOrientation, HLR)
    iso = add_view(s, doc, 34.5, 21.8, 0.34, C.kCurrentViewOrientation, SH)
    print("  views", (VT.Position.X, VT.Position.Y), VT.Width, VT.Height, "|", (VS.Position.X, VS.Position.Y), VS.Width, VS.Height, "| iso", iso.Width, iso.Height)
    dims = []

    def XT(u): return cx + (u - 58.5) * SC / 10.0
    def YT(v): return cy_t + v * SC / 10.0
    def XS(u): return cx + (u - 58.5) * SC / 10.0
    def YS(w): return cy_s + w * SC / 10.0

    # circles in top view (hidden-line style shows bores?)
    c_big_out = find_circle(VT, XT(0), YT(0), 24 * SC / 10.0)
    c_big_in = find_circle(VT, XT(0), YT(0), 17.5 * SC / 10.0)
    c_small_out = find_circle(VT, XT(125), YT(0), 16 * SC / 10.0)
    c_small_in = find_circle(VT, XT(125), YT(0), 9.5 * SC / 10.0)
    # bar edges top view
    h_bar_t = find_hline(VT, YT(12), XT(30), XT(100))
    h_bar_b = find_hline(VT, YT(-12), XT(30), XT(100))
    # side view: boss top/bottom edges are edge-on circles; bar edges are straight lines
    p_big_t = find_pc(VS, XS(0), YS(18))
    p_big_b = find_pc(VS, XS(0), YS(-18))
    p_small_t = find_pc(VS, XS(125), YS(12.5))
    p_small_b = find_pc(VS, XS(125), YS(-12.5))
    h_barS_t = find_hline(VS, YS(6), XS(30), XS(100))
    h_barS_b = find_hline(VS, YS(-6), XS(30), XS(100))

    add_dim("125", lambda: gd.AddLinear(P2(cx + 0.4, 25.65), gi(c_big_out, C.kCenterPointIntent), gi(c_small_out, C.kCenterPointIntent), KH), dims)
    add_dim("24_bar", lambda: gd.AddLinear(P2(XT(62), YT(0)), gi(h_bar_t), gi(h_bar_b), KV), dims)

    def diam(tag, pos, curve):
        return add_dim(tag, lambda: gd.AddDiameter(P2(*pos), gi(curve)), dims)
    diam("D48", (5.7, 19.4), c_big_out)
    diam("D35", (10.8, 18.85), c_big_in)
    diam("D32", (24.55, 19.25), c_small_out)
    diam("D19", (22.0, 19.25), c_small_in)
    add_dim("36", lambda: gd.AddLinear(P2(4.3, cy_s), gi(p_big_t, C.kCenterPointIntent), gi(p_big_b, C.kCenterPointIntent), KV), dims)
    add_dim("25", lambda: gd.AddLinear(P2(26.7, cy_s), gi(p_small_t, C.kCenterPointIntent), gi(p_small_b, C.kCenterPointIntent), KV), dims)
    add_dim("12", lambda: gd.AddLinear(P2(XT(62), cy_s), gi(h_barS_t), gi(h_barS_b), KV), dims)
    set_dims(s, dims)
    gn = s.DrawingNotes.GeneralNotes
    gn.AddFitted(P2(2.2, 28.15), "<StyleOverride FontSize='0.48'>PART 4 — ARM  (H11-P4-ARM)</StyleOverride>")
    gn.AddFitted(P2(2.2, 27.55), "<StyleOverride FontSize='0.27'>ROCKER ARM DETAIL  ·  SHOWN IN HORIZONTAL LAYOUT (VERTICAL IN ASSEMBLY)  ·  SCALE 1.1:1  ·  mm</StyleOverride>")
    notes = (
        "SPECIFICATION:\n"
        "• BIG BOSS: Ø48 OD, Ø35 BORE, 36 LONG.\n"
        "• SMALL BOSS: Ø32 OD, Ø19 BORE, 25 LONG.\n"
        "• CENTRE DISTANCE 125.\n"
        "• WEB: 24 WIDE x 12 THICK, CENTRED ON BOSSES.\n"
        "• UNSPECIFIED FILLETS R3; DEBURR EDGES.\n"
        "• MATERIAL: STEEL OR PER SPECIFICATION."
    )
    gn.AddFitted(P2(27.2, 9.2), notes)
    gn.AddFitted(P2(9.2, 18.35), "<StyleOverride FontSize='0.26'>TOP VIEW (1.1:1)</StyleOverride>")
    gn.AddFitted(P2(9.2, 8.95), "<StyleOverride FontSize='0.26'>SIDE ELEVATION (1.1:1)</StyleOverride>")
    gn.AddFitted(P2(32.7, 17.55), "<StyleOverride FontSize='0.26'>ISOMETRIC VIEW</StyleOverride>")
    export_drawing(d, "part4_arm_drawing")


# ============================================================================
# M22 HARDWARE - WASHER + HEX NUT
# ============================================================================
def draw_hardware():
    print("\n=== M22 HARDWARE DRAWING ===")
    close_all(app, skip_save=True)
    wdoc = open_doc(app, os.path.join(OUT, "m22_washer.ipt"), True)
    iso_view(app, (0.8, -1.0, 0.7), (0, 0, 1)); wdoc.Save()
    ndoc = open_doc(app, os.path.join(OUT, "m22_hex_nut.ipt"), True)
    # bring nut to front to save its camera? open second doc is active now
    iso_view(app, (0.8, -1.0, 0.7), (0, 0, 1)); ndoc.Save()
    d, s = new_dwg("M22 Washer and Hex Nut", "ISO-M22-HW", "M22 plain washer and hex nut")
    gi = s.CreateGeometryIntent; gd = s.DrawingDimensions.GeneralDimensions
    KH, KV = C.kHorizontalDimensionType, C.kVerticalDimensionType
    dims = []

    # --- washer (scale 2.5:1)
    SW = 2.5; wcx, wcy_t, wcy_e = 9.5, 21.3, 12.8
    WTOP = add_view(s, wdoc, wcx, wcy_t, SW, C.kDefaultViewOrientation, HLR)
    WE = add_view(s, wdoc, wcx, wcy_e, SW, C.kBottomViewOrientation, HLR)
    w_out = find_circle(WTOP, wcx, wcy_t, 19.5 * SW / 10.0)
    w_in = find_circle(WTOP, wcx, wcy_t, 11.5 * SW / 10.0)
    add_dim("washer OD39", lambda: gd.AddDiameter(P2(wcx + 5.35, wcy_t), gi(w_out)), dims)
    add_dim("washer ID23", lambda: gd.AddDiameter(P2(wcx - 5.35, wcy_t), gi(w_in)), dims)
    p_we_t = find_pc(WE, wcx, wcy_e + 1.5 * SW / 10.0)
    p_we_b = find_pc(WE, wcx, wcy_e - 1.5 * SW / 10.0)
    add_dim("washer t3", lambda: gd.AddLinear(P2(wcx + 5.6, wcy_e), gi(p_we_t, C.kCenterPointIntent), gi(p_we_b, C.kCenterPointIntent), KV), dims)

    # --- nut (scale 2.0:1)
    SN = 2.0; ncx, ncy_t, ncy_e = 26.0, 21.3, 12.8
    NTOP = add_view(s, ndoc, ncx, ncy_t, SN, C.kDefaultViewOrientation, HLR)
    NE = add_view(s, ndoc, ncx, ncy_e, SN, C.kBottomViewOrientation, HLR)
    # hex flats at y=+-17mm -> sheet +-3.4cm ; bore 11.1mm -> 2.22cm
    n_flat_t = find_hline(NTOP, ncy_t + 17.0 * SN / 10.0, ncx - 1.6, ncx + 1.6)
    n_flat_b = find_hline(NTOP, ncy_t - 17.0 * SN / 10.0, ncx - 1.6, ncx + 1.6)
    add_dim("nut AF34", lambda: gd.AddLinear(P2(ncx + 5.9, ncy_t), gi(n_flat_t), gi(n_flat_b), KV), dims)
    try:
        n_bore = find_circle(NTOP, ncx, ncy_t, 11.1 * SN / 10.0, tol=0.08)
        dm = add_dim("nut bore", lambda: gd.AddDiameter(P2(ncx - 4.75, ncy_t), gi(n_bore)), dims)
        override_text(dm, "M22")
    except Exception as e:
        print("  nut bore dim skip", str(e)[:100])
    ne_t = find_hline(NE, ncy_e + 9.0 * SN / 10.0, ncx - 1.6, ncx + 1.6)
    ne_b = find_hline(NE, ncy_e - 9.0 * SN / 10.0, ncx - 1.6, ncx + 1.6)
    add_dim("nut h18", lambda: gd.AddLinear(P2(ncx - 5.2, ncy_e), gi(ne_t), gi(ne_b), KV), dims)
    set_dims(s, dims)

    # iso mini views using current saved camera per doc
    WI = add_view(s, wdoc, 36.3, 23.0, 0.55, C.kCurrentViewOrientation, SH)
    NI = add_view(s, ndoc, 36.3, 13.5, 0.65, C.kCurrentViewOrientation, SH)

    gn = s.DrawingNotes.GeneralNotes
    gn.AddFitted(P2(2.2, 28.15), "<StyleOverride FontSize='0.48'>M22 WASHER &amp; HEX NUT  (STANDARD HARDWARE)</StyleOverride>")
    gn.AddFitted(P2(2.2, 27.55), "<StyleOverride FontSize='0.27'>ITEMS 5 &amp; 6 OF BILL OF MATERIALS  ·  ALL DIMENSIONS IN mm</StyleOverride>")
    gn.AddFitted(P2(4.0, 15.15), "<StyleOverride FontSize='0.30'>ITEM 5 — PLAIN WASHER M22 (ISO 7089)  ·  SCALE 2.5:1</StyleOverride>")
    gn.AddFitted(P2(22.2, 15.15), "<StyleOverride FontSize='0.30'>ITEM 6 — HEX NUT M22 (ISO 4032)  ·  SCALE 2:1</StyleOverride>")
    gn.AddFitted(P2(2.0, 8.4),
                 "NUT: ACROSS FLATS 34, HEIGHT 18, BORE M22 (22.2 CLEARANCE IN MODEL);\n"
                 "HEX CORNERS CHAMFERED 2 x 45°.  MATERIAL: STEEL, CLASS 8 OR EQUIV.\n"
                 "WASHER: OD 39, ID 23, THICKNESS 3.  MATERIAL: STEEL, HARDENED OR EQUIV.")
    gn.AddFitted(P2(34.4, 19.6), "<StyleOverride FontSize='0.26'>WASHER ISO</StyleOverride>")
    gn.AddFitted(P2(34.4, 9.8), "<StyleOverride FontSize='0.26'>NUT ISO</StyleOverride>")
    export_drawing(d, "m22_hardware_drawing")


# ============================================================================
# PART 1 - BASE (dimensioned front + top/plan views)
# ============================================================================
def draw_part1():
    print("\n=== PART 1 DRAWING ===")
    close_all(app, skip_save=True)
    doc = open_doc(app, os.path.join(OUT, "part1_base.ipt"), True)
    iso_view(app, (0.95, -1.0, 0.72), (0, 0, 1)); doc.Save()
    d, s = new_dwg("Exercise H11 - Part 1 Base", "H11-P1-BASE", "Base detail drawing")
    gi = s.CreateGeometryIntent; gd = s.DrawingDimensions.GeneralDimensions
    KH, KV = C.kHorizontalDimensionType, C.kVerticalDimensionType
    SC = 0.75
    cx = 11.2
    cy_t = 21.8          # top/plan view centre
    cy_f = 10.0          # front elevation centre
    ZMID = 132.7 / 2.0   # bbox Z centre (fin top 132.7)
    VT = add_view(s, doc, cx, cy_t, SC, C.kDefaultViewOrientation, HLR)
    VF = add_view(s, doc, cx, cy_f, SC, C.kBottomViewOrientation, HLR)
    iso = add_view(s, doc, 33.3, 22.1, 0.36, C.kCurrentViewOrientation, SH)
    print("  views top", VT.Width, VT.Height, "| front", VF.Width, VF.Height, "| iso", iso.Width, iso.Height)
    dims = []

    def X(x): return cx + x * SC / 10.0
    def YT(y): return cy_t + y * SC / 10.0
    def YF(z): return cy_f + (z - ZMID) * SC / 10.0

    # ---------- top view lookups
    vx_l = find_vline(VT, X(-76), YT(-58), YT(58))
    vx_r = find_vline(VT, X(76), YT(-58), YT(58))
    vx_rib_l = find_vline(VT, X(-5), YT(-60), YT(-34))
    vx_rib_r = find_vline(VT, X(5), YT(-60), YT(-34))

    def h_either(v, cyc, off, xlo, xhi):
        try:
            return find_hline(v, cyc + off, xlo, xhi)
        except Exception:
            return find_hline(v, cyc - off, xlo, xhi)

    # top view Y offsets at scale .75: 1mm = .075 cm
    k = SC / 10.0
    h125_t = h_either(VT, cy_t, 62.5 * k, X(-76), X(-60))
    h125_b = h_either(VT, cy_t, -62.5 * k, X(-76), X(-60))
    # choose whichever is upper/lower regardless of sign
    h62 = sorted([h125_t, h125_b], key=lambda c: c.StartPoint.Y)
    h125_bot, h125_top = h62[0], h62[1]
    h64_a = h_either(VT, cy_t, 32 * k, X(-35), X(-15))
    h64_b = h_either(VT, cy_t, -32 * k, X(-35), X(-15))
    h64_pair = sorted([h64_a, h64_b], key=lambda c: c.StartPoint.Y)
    h38_a = h_either(VT, cy_t, 19 * k, X(-5), X(5))
    h38_b = h_either(VT, cy_t, -19 * k, X(-5), X(5))
    h38_pair = sorted([h38_a, h38_b], key=lambda c: c.StartPoint.Y)

    # hole circles Ø20 (sheet radius 0.75) and pad circles Ø38 (radius 1.425)
    cands = circles_of(VT)
    holes = [(x, y, c) for r, x, y, c in cands if abs(r - 10.0 * k) < 0.04]
    pads = [(x, y, c) for r, x, y, c in cands if abs(r - 19.0 * k) < 0.04]
    print("  top holes:", [(round(x, 2), round(y, 2)) for x, y, _ in holes], "pads:", [(round(x, 2), round(y, 2)) for x, y, _ in pads])

    def hole_at(sx):
        hs = [h for h in holes if abs(h[0] - sx) < 0.08]
        if not hs:
            raise LookupError("hole at x=%.3f" % sx)
        hs.sort(key=lambda h: -h[1])   # upper in sheet
        return hs[0]

    h_lt = hole_at(X(-51)); h_rt = hole_at(X(51))
    h_lb = [h for h in holes if abs(h[0] - X(-51)) < 0.08 and abs(h[1] - h_lt[1]) > 1.0][0]
    h_rb = [h for h in holes if abs(h[0] - X(51)) < 0.08 and abs(h[1] - h_rt[1]) > 1.0][0]

    # dimensions top view
    add_dim("152", lambda: gd.AddLinear(P2(cx, YT(-69.5)), gi(vx_l), gi(vx_r), KH), dims)
    add_dim("102", lambda: gd.AddLinear(P2(cx, YT(64.0)), gi(h_lt[2], C.kCenterPointIntent), gi(h_rt[2], C.kCenterPointIntent), KH), dims)
    add_dim("76", lambda: gd.AddLinear(P2(X(-92), cy_t), gi(h_lt[2], C.kCenterPointIntent), gi(h_lb[2], C.kCenterPointIntent), KV), dims)
    add_dim("125", lambda: gd.AddLinear(P2(X(-106), cy_t), gi(h125_top), gi(h125_bot), KV), dims)
    add_dim("38", lambda: gd.AddLinear(P2(X(92), cy_t), gi(h38_pair[1]), gi(h38_pair[0]), KV), dims)
    add_dim("64", lambda: gd.AddLinear(P2(X(108), cy_t), gi(h64_pair[1]), gi(h64_pair[0]), KV), dims)
    add_dim("10_rib", lambda: gd.AddLinear(P2(cx, YT(-69.0)), gi(vx_rib_l), gi(vx_rib_r), KH), dims)

    # ---------- front view lookups
    # base plate outline at z=0..12
    vf_l = find_vline(VF, X(-76), YF(0), YF(10))
    vf_r = find_vline(VF, X(76), YF(0), YF(10))
    hf_base = find_hline(VF, YF(0), X(-70), X(70))
    hf_top12 = find_hline(VF, YF(12), X(-74), X(-10)) if True else None
    # hub circle Ø82 actual
    cxh = X(0); cyh = YF(75)
    hub_c = find_circle(VF, cxh, cyh, 41.0 * k)
    # find base top line both sides if needed
    try:
        hf_top12a = find_hline(VF, YF(12), X(-74), X(-5))
    except Exception:
        hf_top12a = h_either(VF, cy_f, (12 - ZMID) * k, X(-74), X(-5))
    # lug top/bottom lines z=63 / z=51 around X ~ +38..+50
    h_lug_t = find_hline(VF, YF(63), X(39), X(49))
    h_lug_b = find_hline(VF, YF(51), X(40), X(50))

    add_dim("12_plate", lambda: gd.AddLinear(P2(X(-86), YF(6)), gi(hf_base), gi(hf_top12a), KV), dims)
    add_dim("75", lambda: gd.AddLinear(P2(X(78), YF(37.5)), gi(hf_base), gi(hub_c, C.kCenterPointIntent), KV), dims)
    add_dim("12_lug_t", lambda: gd.AddLinear(P2(X(75), YF(69)), gi(hub_c, C.kCenterPointIntent), gi(h_lug_t), KV), dims)
    add_dim("12_lug_b", lambda: gd.AddLinear(P2(X(75), YF(57)), gi(h_lug_t), gi(h_lug_b), KV), dims)
    add_dim("76_L", lambda: gd.AddLinear(P2(X(-38), 4.25), gi(vf_l), gi(hub_c, C.kCenterPointIntent), KH), dims)
    add_dim("76_R", lambda: gd.AddLinear(P2(X(38), 4.25), gi(hub_c, C.kCenterPointIntent), gi(vf_r), KH), dims)
    # hub OD Ø82 as horizontal diameter callout to the right
    add_dim("D82", lambda: gd.AddDiameter(P2(X(48), YF(75)), gi(hub_c)), dims)
    # pad height 3: pad top edge-on circle center at (-51, z=15)
    try:
        pad_t_c = find_pc(VF, X(-51), YF(15))
        add_dim("3_pad", lambda: gd.AddLinear(P2(X(72), YF(13.5)), gi(hf_top12a), gi(pad_t_c, C.kCenterPointIntent), KV), dims)
    except Exception as e:
        print("  3_pad skip:", str(e)[:90])
    set_dims(s, dims)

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
    gn.AddFitted(P2(6.2, 16.55), "<StyleOverride FontSize='0.26'>PLAN VIEW (0.75:1)</StyleOverride>")
    gn.AddFitted(P2(7.4, 4.25), "<StyleOverride FontSize='0.26'>FRONT ELEVATION (0.75:1)</StyleOverride>")
    gn.AddFitted(P2(30.8, 18.9), "<StyleOverride FontSize='0.26'>ISOMETRIC VIEW (0.36:1)</StyleOverride>")
    export_drawing(d, "part1_base_drawing")


draw_part2()
draw_part3()
draw_part4()
draw_hardware()
print("\nALL PART DRAWINGS DONE")
