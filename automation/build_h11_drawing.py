# Exercise H11 - 90-degree rocker arm: 2-sheet A3 drawing (assembly + Part 1 Base detail)
import os, time, math
import pymupdf
from inv_helpers import *

TEMPLATE = r"C:\Users\Public\Documents\Autodesk\Inventor 2027\Templates\en-US\Metric\ISO.idw"
OUT = r"<REPO_ROOT>"
IAM = os.path.join(OUT, "h11_rocker_arm.iam")
BASE = os.path.join(OUT, "part1_base.ipt")
IDW = os.path.join(OUT, "h11_drawing.idw")
PDF = os.path.join(OUT, "h11_drawing.pdf")

close_all(app, skip_save=True)
asm_doc = open_doc(app, IAM, True)
base_doc = open_doc(app, BASE, True)

d = new_drawing(app, TEMPLATE)
s1 = d.Sheets.Item(1)
s1.Name = "Assembly"
P2 = lambda x, y: app.TransientGeometry.CreatePoint2d(x, y)

for ps_name, pairs in [
    ("Inventor Summary Information", {"Title": "Exercise H11 - 90-degree Rocker Arm", "Author": "OpenCode / Inventor 2027"}),
    ("Design Tracking Properties", {"Part Number": "H11-ASSY", "Description": "90-degree rocker arm assembly drawing"}),
]:
    try:
        ps = d.PropertySets.Item(ps_name)
        for k, v in pairs.items():
            ps.Item(k).Value = v
    except Exception as e:
        print("iProps warn", e)

HLR = C.kHiddenLineRemovedDrawingViewStyle
SH = C.kShadedDrawingViewStyle


def add_view(sheet, doc, cx, cy, scale, orient, style=HLR):
    v = sheet.DrawingViews.AddBaseView(doc, P2(cx, cy), scale, orient, style, "", None, None)
    time.sleep(0.8)
    return v


def vex(v):
    dc = v.DrawingCurves
    xs, ys = [], []
    for i in range(1, dc.Count + 1):
        c = dc.Item(i)
        for attr in ("StartPoint", "EndPoint", "MidPoint"):
            try:
                p = getattr(c, attr)
                if p is not None:
                    xs.append(p.X); ys.append(p.Y)
            except Exception:
                pass
    return (min(xs), max(xs), min(ys), max(ys)) if xs else (0, 0, 0, 0)


# ============================================================================
# SHEET 1 - ASSEMBLY
# ============================================================================
SC = 0.55
VF = add_view(s1, asm_doc, 10.2, 12.9, SC, C.kBottomViewOrientation)
VS = s1.DrawingViews.AddProjectedView(VF, P2(20.5, 12.9), HLR, SC)
time.sleep(0.9)
VT = add_view(s1, asm_doc, 10.2, 23.45, SC, C.kDefaultViewOrientation)
VI = add_view(s1, asm_doc, 34.0, 20.6, 0.33, C.kCurrentViewOrientation, SH)
for nm, v in (("VF", VF), ("VS", VS), ("VT", VT), ("VI", VI)):
    print(f"S1 {nm}: pos=({v.Position.X:.2f},{v.Position.Y:.2f}) W={v.Width:.2f} H={v.Height:.2f} ext={tuple(round(a,2) for a in vex(v))}")

gn = s1.DrawingNotes.GeneralNotes
gn.AddFitted(P2(2.2, 28.15), "<StyleOverride FontSize='0.48'>EXERCISE H11 — 90-DEGREE ROCKER ARM</StyleOverride>")
gn.AddFitted(P2(2.2, 27.55), "<StyleOverride FontSize='0.27'>ASSEMBLY DRAWING  ·  ARM IN VERTICAL POSITION  ·  ALL DIMENSIONS IN mm</StyleOverride>")

bom = (
    "BILL OF MATERIALS\n"
    "1. BASE  (H11-P1-BASE)  —  QTY 1\n"
    "2. FULCRUM PIN  (H11-P2-PIN)  —  QTY 1\n"
    "3. BUSH  (H11-P3-BUSH)  —  QTY 1\n"
    "4. ARM  (H11-P4-ARM)  —  QTY 1\n"
    "5. WASHER M22  (ISO 7089)  —  QTY 1\n"
    "6. HEX NUT M22  (ISO 4032)  —  QTY 1\n"
    "\n"
    "NOTES:\n"
    "1. PIN HEAD D45 ON +Y SIDE; WASHER & M22 NUT ON -Y SIDE.\n"
    "2. BUSH D35/D28x36 AND ARM BIG BOSS (36) FIT IN 38 SLOT.\n"
    "3. FRONT VIEW LOOKS FROM -Y (NUT SIDE); SEE ISO FOR PIN HEAD.\n"
    "4. PIVOT AXIS AT Z = 75; ARM LENGTH C/C = 125 (VERTICAL).\n"
    "5. M22 THREADS SHOWN SIMPLIFIED IN SOLID MODEL."
)
gn.AddFitted(P2(25.7, 15.6), bom)

gn.AddFitted(P2(7.2, 6.15), "<StyleOverride FontSize='0.26'>FRONT VIEW (0.55:1)</StyleOverride>")
gn.AddFitted(P2(18.1, 6.15), "<StyleOverride FontSize='0.26'>RIGHT VIEW (0.55:1)</StyleOverride>")
gn.AddFitted(P2(16.6, 25.95), "<StyleOverride FontSize='0.26'>TOP VIEW (0.55:1)</StyleOverride>")
gn.AddFitted(P2(32.5, 17.05), "<StyleOverride FontSize='0.26'>ISOMETRIC VIEW (0.33:1)</StyleOverride>")

# ============================================================================
# SHEET 2 - PART 1 BASE DETAIL
# ============================================================================
s2 = d.Sheets.Add(C.kA3DrawingSheetSize, C.kLandscapePageOrientation, "Part 1 Base")
s2.AddDefaultBorder()
s2.AddTitleBlock(s1.TitleBlock.Definition)
time.sleep(0.8)
VF2 = add_view(s2, base_doc, 11.0, 11.0, 0.7, C.kBottomViewOrientation)
VS2 = s2.DrawingViews.AddProjectedView(VF2, P2(22.0, 11.0), HLR, 0.7)
time.sleep(0.9)
VT2 = add_view(s2, base_doc, 11.0, 20.6, 0.7, C.kDefaultViewOrientation)
VI2 = add_view(s2, base_doc, 33.3, 22.3, 0.36, C.kCurrentViewOrientation, SH)
for nm, v in (("VF2", VF2), ("VS2", VS2), ("VT2", VT2), ("VI2", VI2)):
    print(f"S2 {nm}: pos=({v.Position.X:.2f},{v.Position.Y:.2f}) W={v.Width:.2f} H={v.Height:.2f} ext={tuple(round(a,2) for a in vex(v))}")

gn2 = s2.DrawingNotes.GeneralNotes
gn2.AddFitted(P2(2.2, 28.15), "<StyleOverride FontSize='0.48'>PART 1 — BASE  (H11-P1-BASE)</StyleOverride>")
gn2.AddFitted(P2(2.2, 27.55), "<StyleOverride FontSize='0.27'>CAST / MACHINED SUPPORT BRACKET  ·  UNSPECIFIED RADII R3  ·  ALL DIMENSIONS IN mm</StyleOverride>")

specs2 = (
    "FEATURE SUMMARY (REF. EXERCISE H11):\n"
    "• BASE PLATE 152 x 125 x 12.\n"
    "• 4 MOUNTING HOLES D20 THRU AT PITCH 102 x 76 (X +-51, Y +-38).\n"
    "• 4 RAISED PADS D38 x 3 HIGH (TOP Z=15) WITH R3 BASE FILLETS.\n"
    "• SPLIT HUB OD82 x 64 LONG (Y +-32), AXIS AT Z=75:\n"
    "   - FRONT CHEEK 13 THK (+Y), BORE D28;\n"
    "   - REAR CHEEK 13 THK (-Y), BORE D22;\n"
    "   - 38 WIDE ARM SLOT, D58 RELIEF CAVITY BETWEEN CHEEKS.\n"
    "• RIGHT BRIDGE LUG 38 WIDE, Z 51..63, EXTENDS TO X=+57, R6.\n"
    "• TOP-LEFT FIN 12 THK, 38 LONG (R6 ENDS), TOP TO Z=132.7.\n"
    "• GUSSET WEB 10 THK (Y +-5) + CENTRAL RIB 10 THK (X +-5).\n"
    "• HUB OUTER EDGE FILLETS R6; RIGHT LUG EDGE FILLETS R6."
)
gn2.AddFitted(P2(25.4, 17.9), specs2)
gn2.AddFitted(P2(8.2, 5.35), "<StyleOverride FontSize='0.26'>FRONT VIEW (0.7:1)</StyleOverride>")
gn2.AddFitted(P2(19.6, 5.35), "<StyleOverride FontSize='0.26'>RIGHT VIEW (0.7:1)</StyleOverride>")
gn2.AddFitted(P2(16.75, 24.75), "<StyleOverride FontSize='0.26'>TOP VIEW (0.7:1)</StyleOverride>")
gn2.AddFitted(P2(31.0, 18.85), "<StyleOverride FontSize='0.26'>ISOMETRIC VIEW (0.36:1)</StyleOverride>")

# ------------------------------------------------------------------ save/export
TMP = r"<USERPROFILE>\AppData\Local\Temp\opencode\h11"
try:
    s1.Activate()
except Exception:
    pass
save_doc(d, IDW)
# PDF translator exports only the active sheet -> export each sheet then merge
tmp_pdfs = []
for i in range(1, d.Sheets.Count + 1):
    d.Sheets.Item(i).Activate()
    time.sleep(0.6)
    tpdf = os.path.join(TMP, f"h11_dwg_sheet{i}.pdf")
    export_file(app, d, tpdf)
    tmp_pdfs.append(tpdf)
    print("exported temp sheet", i, tpdf)
merged = pymupdf.open()
for f in tmp_pdfs:
    src = pymupdf.open(f)
    merged.insert_pdf(src)
merged.save(PDF)
merged.close()
docpdf = pymupdf.open(PDF)
print("PDF pages:", docpdf.page_count)
for i, page in enumerate(docpdf):
    fn = os.path.join(OUT, f"h11_drawing_p{i+1}.png")
    page.get_pixmap(dpi=120).save(fn)
    print("PAGE", i + 1, fn)
d.Sheets.Item(1).Activate()
try:
    d.Save()
except Exception as e:
    print("save warn:", e)
print("SAVED", IDW, PDF)
