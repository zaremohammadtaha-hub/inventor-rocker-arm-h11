# H11 — 90° Rocker Arm Assembly

**Exercise H11: a pedestal-mounted rocker arm on a fulcrum pin with a bronze bush, retained by M22 washer and hex nut — 6 native parts, 6 IDW sheets and a 6-page drawing package.**

![H11 rocker arm assembly — isometric front view](media/hero.png)

![Autodesk Inventor 2027](https://img.shields.io/badge/Autodesk%20Inventor-2027-FF6A00)
![Status](https://img.shields.io/badge/status-exercise%20%C2%B7%20no%20stress%20analysis-blue)
![License](https://img.shields.io/badge/license-not%20specified-lightgrey)

[English](README.md) | [فارسی](README.fa.md)

---

## At a glance

| | |
|---|---|
| **Project code** | H11 — 90° rocker arm assembly (drawing exercise) |
| **Type** | Rocker arm on a fulcrum pin supported in a split hub of a pedestal base, with bronze bush, M22 washer and M22 hex nut |
| **Parts** | 6 part files: base, fulcrum pin, bush, arm + 2 standard hardware items (M22 nut, M22 washer) |
| **Assembly** | 6 line items / 6 occurrences · pin head on +Y, washer and nut on −Y · arm vertical, pivot axis Z = 75 mm, arm centre distance 125 mm |
| **Drawings** | 6 native IDW sheets (assembly 2 sheets + base, pin, bush, arm and M22 hardware) → 6-page package PDF |
| **Exports** | Assembly STEP + STL; pin, bush and arm STEP |
| **Tooling** | Autodesk Inventor Professional 2027 · mm |
| **Status** | **Exercise / educational model** — CAD and drawing package complete; **no stress/load analysis and no separate QA report** |
| **Designed by** | Taha Zare |

---

## Overview

H11 is a classic drafting/CAD exercise: a 90° rocker arm rotating on a fulcrum pin that is carried by a split-hub pedestal base. The arm's large boss runs on a pressed-in bronze bush inside the 38 mm central slot of the hub; the pin passes through the front cheek (Ø28), bush and arm boss, exits through the rear cheek (Ø22) and is clamped by an M22 washer and ISO 4032 hex nut. The base has four Ø20 through holes and four raised Ø38 pads for mounting.

The repository is organized for reading and opening the model: native parts and drawings under `cad/`, PDF/PNG copies of every sheet under `drawings/`, STEP/STL under `exports/step_stl/`, and part renders under `media/renders/`.

---

## Key specifications

| Feature | Value |
|---|---|
| Base | 152 × 125 × 12 mm; 4 × Ø20 through holes on 102 × 76 mm pitch (X = ±51, Y = ±38); 4 raised pads Ø38 × 3 mm (top Z = 15) |
| Split hub | Ø82 × 64 mm (Y = ±32) centred at Z = 75; **+Y front cheek** 13 thick, bore Ø28; **−Y rear cheek** 13 thick, bore Ø22; central slot **38 wide** with Ø58 relief cavity |
| Base features | Right bridge lug 38 wide, Z = 51…63, extends to X = +57; top-left fin 12 thick, 38 long, top at Z = 132.7; gusset web 10 thick + central rib 10 thick; R6 hub/lug fillets, unspecified R3 |
| Arm | Vertical; pivot axis Z = 75; centre distance 125 mm; big boss Ø48 / Ø35 × 36; small boss Ø32 / Ø19 × 25; web 24 wide × 12 thick |
| Bush | OD 35 / ID 28 × 36 mm, bronze — bush and arm big boss (36 mm) fit the 38 mm central slot |
| Fulcrum pin | Head Ø45 × 15; shank Ø28 × 50; thread M22 × 40 (30 mm full thread); overall L = 105; tip chamfer 2 × 45°; steel class 8.8; simplified thread |
| M22 washer | ISO 7089: OD 39 / ID 23 × 3 mm |
| M22 hex nut | ISO 4032: 34 A/F × 18 mm; modelled bore Ø22.2 |
| Orientation | Pin head bears on the +Y face; washer and nut on the −Y face |

### Bill of materials (6 line items, 6 occurrences)

| Item | Part file | Description | Qty |
|---|---|---|---:|
| 1 | [`part1_base.ipt`](cad/part1_base.ipt) | Pedestal base | 1 |
| 2 | [`part2_fulcrum_pin.ipt`](cad/part2_fulcrum_pin.ipt) | Fulcrum pin, M22 thread | 1 |
| 3 | [`part3_bush.ipt`](cad/part3_bush.ipt) | Bronze bush Ø35/Ø28 × 36 | 1 |
| 4 | [`part4_arm.ipt`](cad/part4_arm.ipt) | 90° rocker arm | 1 |
| 5 | [`m22_washer.ipt`](cad/m22_washer.ipt) | M22 washer ISO 7089 | 1 |
| 6 | [`m22_hex_nut.ipt`](cad/m22_hex_nut.ipt) | M22 hex nut ISO 4032 | 1 |

---

## Status, limitations & open items

- **Exercise model only.** H11 is a CAD/drawing exercise; it is not a released mechanical design.
- **No stress / load analysis** (hand calculations, FEA, fatigue or pin/bush bearing checks) is included in this repository.
- **No separate QA report** was produced. There is no recorded interference run, constraint audit or tolerance-stack report in the package.
- **Simplified thread** on the fulcrum pin (cosmetic/simplified M22 thread representation); the nut bore is modelled Ø22.2 for clearance representation.
- **Hardware is represented by simplified envelopes** (washer and nut modelled to ISO 7089 / ISO 4032 dimensions but without thread helix, chamfers or markings).
- **Drawing package** — 6 sheets: assembly (2) + base + pin + bush + arm + M22 hardware. Dimensions are verified as drawn; no GD&T scheme, material specifications or heat-treatment notes are released.
- **Duplicate source drawing** — the original `h11_drawing.idw` is byte-identical to `h11_assembly_drawing.idw` (same SHA-256); the duplicate is not included.

---

## Repository layout

```text
inventor-rocker-arm-h11/
├─ cad/                              native Inventor model
│  ├─ h11_rocker_arm.iam             main assembly (6 occurrences)
│  ├─ part1_base.ipt · part2_fulcrum_pin.ipt · part3_bush.ipt · part4_arm.ipt
│  ├─ m22_hex_nut.ipt · m22_washer.ipt
│  ├─ h11_assembly_drawing.idw       assembly drawing (2 sheets)
│  └─ part1_base_drawing.idw · part2_fulcrum_pin_drawing.idw · part3_bush_drawing.idw
│     part4_arm_drawing.idw · m22_hardware_drawing.idw
├─ drawings/
│  ├─ pdf/                           h11_drawing_package.pdf + individual sheet PDFs (7 pages total)
│  └─ previews/                      PNG previews of the assembly and part sheets
├─ exports/step_stl/                 h11_rocker_arm.step/.stl, part2, part3, part4 STEP
├─ media/                            hero.png, renders/ (16 PNG: assembly, base, pin, bush, arm, M22 hardware)
└─ automation/                       build scripts (reference copy)
```

Excluded from publication: `OldVersions/`, `*.bak`, `*.000N.*`, scratch and duplicate files.

---

## Deliverables

| Deliverable | Where |
|---|---|
| 6-page drawing package (A3, PDF) | [`drawings/pdf/h11_drawing_package.pdf`](drawings/pdf/h11_drawing_package.pdf) |
| Assembly drawing (2 sheets) | [`drawings/pdf/h11_assembly_drawing.pdf`](drawings/pdf/h11_assembly_drawing.pdf) · previews [`p1`](drawings/previews/h11_assembly_drawing_p1.png), [`p2`](drawings/previews/h11_assembly_drawing_p2.png) |
| Part / hardware sheets | [`part1_base_drawing.pdf`](drawings/pdf/part1_base_drawing.pdf) · [`part2_fulcrum_pin_drawing.pdf`](drawings/pdf/part2_fulcrum_pin_drawing.pdf) · [`part3_bush_drawing.pdf`](drawings/pdf/part3_bush_drawing.pdf) · [`part4_arm_drawing.pdf`](drawings/pdf/part4_arm_drawing.pdf) · [`m22_hardware_drawing.pdf`](drawings/pdf/m22_hardware_drawing.pdf) |
| STEP / STL exports | [`exports/step_stl/h11_rocker_arm.step`](exports/step_stl/h11_rocker_arm.step) · [`.stl`](exports/step_stl/h11_rocker_arm.stl) · [`part2_fulcrum_pin.step`](exports/step_stl/part2_fulcrum_pin.step) · [`part3_bush.step`](exports/step_stl/part3_bush.step) · [`part4_arm.step`](exports/step_stl/part4_arm.step) |
| Renders | [`media/renders/`](media/renders) — assembly (5 views), base (5 views), pin, bush, arm (2 views), M22 nut & washer |
| Automation scripts | [`automation/`](automation) |

---

## Opening the CAD

1. Clone the repository (or download the ZIP and extract the **whole folder**).
2. In Autodesk Inventor Professional 2027 open [`cad/h11_rocker_arm.iam`](cad/h11_rocker_arm.iam). All parts are in the same `cad/` folder, so links resolve automatically. If a link is not found, resolve it once in the Resolve Link dialog.
3. **Keep the `.iam`, `.ipt` and `.idw` files together in `cad/`** — the drawings reference the parts by relative path.
4. Using an older Inventor release? Use the STEP/STL files in `exports/step_stl/` (geometry only).

---

## Automation scripts

`automation/` contains the Python/COM build scripts (base, parts, assembly and drawings) as a **reference copy**: written for Autodesk Inventor Professional 2027 via `win32com` and the author's original workspace layout (`<WORKSPACE>` / `<REPO_ROOT>` / `<USERPROFILE>` replace local paths). Shared helper modules from the authoring workspace are not bundled, output paths follow the original layout, and the scripts overwrite outputs — never run them against your only copy.

---

## Credits & license

- **Design, CAD modelling, drawings and documentation:** Taha Zare.
- **Automation:** Python + Autodesk Inventor COM scripts (`automation/`).
- **License:** no license has been selected for this repository yet. No `LICENSE` file is included, so all rights are reserved by default; add a license before reusing or redistributing the files.
