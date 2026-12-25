# Exercise H11 - 90-degree rocker arm assembly
# Assembly coordinate system = Part 1 Base coordinates (X width, Y depth, Z up; pivot at X=0,Z=75 along Y).
import os, math, time
from inv_helpers import *

OUT = r"<REPO_ROOT>"
BASE = os.path.join(OUT, "part1_base.ipt")
PIN = os.path.join(OUT, "part2_fulcrum_pin.ipt")
BUSH = os.path.join(OUT, "part3_bush.ipt")
ARM = os.path.join(OUT, "part4_arm.ipt")
WASHER = os.path.join(OUT, "m22_washer.ipt")
NUT = os.path.join(OUT, "m22_hex_nut.ipt")
IAM = os.path.join(OUT, "h11_rocker_arm.iam")
STEP = os.path.join(OUT, "h11_rocker_arm.step")
STL = os.path.join(OUT, "h11_rocker_arm.stl")

close_all(app, skip_save=True)
for p in (BASE, PIN, BUSH, ARM, WASHER, NUT):
    if not os.path.isfile(p):
        raise FileNotFoundError(p)

asm = new_assembly(app)
acomp = asm.ComponentDefinition
tg_ = app.TransientGeometry


def place(path, name, org_mm, x_l, y_l, z_l, ground=False):
    mk = tg_.CreateMatrix()
    org = tg_.CreatePoint(mm(org_mm[0]), mm(org_mm[1]), mm(org_mm[2]))
    mk.SetCoordinateSystem(org, tg_.CreateVector(*x_l), tg_.CreateVector(*y_l), tg_.CreateVector(*z_l))
    occ = acomp.Occurrences.Add(path, mk)
    try:
        occ.Name = name
    except Exception as e:
        print("name warn", e)
    if ground:
        try: occ.Grounded = True
        except Exception as e: print("ground warn", e)
    return occ


# 1) Base: identity
occ_base = place(BASE, "01_Base", (0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1), ground=True)

# 2) Fulcrum pin: local +Z (head outer face -> tip) -> global -Y; local X -> global X, local Y -> global Z.
#    Head outer face at Y=+47, head inner face at Y=+32 (front cheek), shank through to Y=-18, M22 to tip Y=-58.
#    local (x,y,z) -> global (x, 47 - z, 75 + y)
occ_pin = place(PIN, "02_Fulcrum_Pin", (0, 47, 75), (1, 0, 0), (0, 0, 1), (0, -1, 0))

# 3) Bush: local z 0..36 -> global Y +18..-18 (centred in arm big boss)
#    local (x,y,z) -> global (x, 18 - z, 75 + y)
occ_bush = place(BUSH, "03_Bush", (0, 18, 75), (1, 0, 0), (0, 0, 1), (0, -1, 0))

# 4) Arm: local big boss centre (0,0,0) -> global (0,0,75); local X (arm length 125) -> global +Z; local Z -> global +Y.
#    local (x,y,z) -> global (y, z, 75 + x)
occ_arm = place(ARM, "04_Arm_Vertical", (0, 0, 75), (0, 0, 1), (1, 0, 0), (0, 1, 0))

# 5) Washer M22 on back cheek outer face (Y=-32 -> -35)
#    local (x,y,z) -> global (x, -32 - z, 75 + y)
occ_was = place(WASHER, "05_Washer_M22", (0, -32, 75), (1, 0, 0), (0, 0, 1), (0, -1, 0))

# 6) Hex nut M22 after washer: local z 0..18 -> global Y -35..-53
#    local (x,y,z) -> global (x, -35 - z, 75 + y)
occ_nut = place(NUT, "06_HexNut_M22", (0, -35, 75), (1, 0, 0), (0, 0, 1), (0, -1, 0))

print("Occurrences:", acomp.Occurrences.Count)
for i in range(1, acomp.Occurrences.Count + 1):
    o = acomp.Occurrences.Item(i)
    try:
        print("  ", i, o.Name, o.ReferencedDocumentDescriptor.FullDocumentName)
    except Exception:
        print("  ", i, o.Name)

# assembly iProperties
try:
    asm.PropertySets.Item("Inventor Summary Information").Item("Title").Value = "Exercise H11 - 90-degree Rocker Arm"
    asm.PropertySets.Item("Design Tracking Properties").Item("Part Number").Value = "H11-ASSY"
    asm.PropertySets.Item("Design Tracking Properties").Item("Description").Value = "90-degree rocker arm assembly: Base, Fulcrum Pin, Bush, Arm, M22 nut & washer"
except Exception as e:
    print("iProps warn", e)

# previews
views = [
    ("assembly_iso_front.png", (1.0, 1.0, 0.65), (0, 0, 1), 1500, 1400),
    ("assembly_iso_rear.png", (-0.85, -1.0, 0.55), (0, 0, 1), 1500, 1400),
    ("assembly_front.png", (0.0001, 1.0, 0.05), (0, 0, 1), 1200, 1500),
    ("assembly_side.png", (1.0, 0.0001, 0.05), (0, 0, 1), 1200, 1500),
    ("assembly_top.png", (0.0001, -0.0001, 1.0), (0, 1, 0), 1300, 1400),
]
for fn, direction, up, w, h in views:
    try:
        iso_view(app, direction, up=up)
        save_view_image(app, os.path.join(OUT, fn), w, h)
        print("saved", fn)
    except Exception as e:
        print("view warn", fn, e)

# nice reference iso view (from pin head side, arm visible)
iso_view(app, (1.0, 1.0, 0.65), (0, 0, 1))
save_doc(asm, IAM)
export_file(app, asm, STEP)
try:
    export_file(app, asm, STL)
except Exception as e:
    print("STL warn", e)
print("SAVED", IAM)
print("EXPORTED", STEP, STL)
