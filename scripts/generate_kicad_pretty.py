import json
import os
import shutil
import hashlib
import uuid

SRC_REPO = "/Users/a1-6/Project/tryOPC/qa/cad-distribution-20261218/github-repos/ic-test-socket-3d-step-library"
OUT_REPO = "/Users/a1-6/Project/tryOPC/qa/cad-distribution-20261218/github-repos/kicad-ic-test-socket-footprints"
PRETTY_DIR = os.path.join(OUT_REPO, "footprints", "IC_Test_Socket_Keepout.pretty")
SHAPES_DIR = os.path.join(OUT_REPO, "3dshapes", "IC_Test_Socket_Keepout.3dshapes")
os.makedirs(PRETTY_DIR, exist_ok=True)
os.makedirs(SHAPES_DIR, exist_ok=True)

def det_uuid(name: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"https://fasticsocket.com/kicad/{name}"))

def fnum(v: float) -> str:
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s

def build_kicad_mod(pkg: dict) -> str:
    slug = pkg["slug"]
    kx = float(pkg["keepout_x_mm"]) / 2.0
    ky = float(pkg["keepout_y_mm"]) / 2.0
    bx = float(pkg["body_x_mm"]) / 2.0
    by = float(pkg["body_y_mm"]) / 2.0
    mx = float(pkg["mount_pitch_x_mm"]) / 2.0
    my = float(pkg["mount_pitch_y_mm"]) / 2.0
    md = float(pkg["mount_hole_d_mm"])
    ch = max(0.5, min(1.5, min(bx, by) * 0.25))
    kch = max(0.8, min(2.0, min(kx, ky) * 0.08))
    desc = (
        f"Preliminary mechanical keep-out & mounting holes for {pkg['code']} IC test socket "
        f"({pkg['lid_style']}, {pkg['keepout_x_mm']}x{pkg['keepout_y_mm']} mm, "
        f"4x {pkg['mount_screw']} NPTH @ {pkg['mount_pitch_x_mm']}x{pkg['mount_pitch_y_mm']} mm, "
        f"est. force {pkg['est_force_kgf_range']} kgf). Verify against released POD before fabrication."
    ).replace('"', "'")
    tags = f"ic-test-socket {pkg['family']} {pkg['short_code']} {pkg['mount_screw']} keepout mechanical"
    ref_y = -(ky + 1.4)
    val_y = ky + 1.4

    # Courtyard pad margin +0.25 mm around nominal keep-out
    cx = kx + 0.25
    cy = ky + 0.25

    lines = [
        f'(footprint "{slug}"',
        '\t(version 20240108)',
        '\t(generator "fasticsocket_kicad_generator")',
        '\t(generator_version "1.0")',
        '\t(layer "F.Cu")',
        f'\t(descr "{desc}")',
        f'\t(tags "{tags}")',
        '\t(attr through_hole exclude_from_pos_files exclude_from_bom)',
        '\t(fp_text reference "SKT**"',
        f'\t\t(at 0 {fnum(ref_y)})',
        '\t\t(layer "F.SilkS")',
        f'\t\t(uuid "{det_uuid(slug + "/ref")}")',
        '\t\t(effects (font (size 1 1) (thickness 0.15)))',
        '\t)',
        '\t(fp_text value "' + pkg["short_code"].replace('"', "'") + '"',
        f'\t\t(at 0 {fnum(val_y)})',
        '\t\t(layer "F.Fab")',
        f'\t\t(uuid "{det_uuid(slug + "/val")}")',
        '\t\t(effects (font (size 1 1) (thickness 0.15)))',
        '\t)',
        '\t(fp_text user "KEEP-OUT: ' + f'{pkg["keepout_x_mm"]}x{pkg["keepout_y_mm"]} mm (verify POD)"',
        '\t\t(at 0 ' + fnum(min(ky - 1.2, by + 2.2)) + ')',
        '\t\t(layer "Cmts.User")',
        f'\t\t(uuid "{det_uuid(slug + "/note")}")',
        '\t\t(effects (font (size 0.8 0.8) (thickness 0.12)))',
        '\t)',
        # Silkscreen outer body outline with Pin-1 chamfer (top-left corner)
        f'\t(fp_line (start {fnum(-kx + kch)} {fnum(-ky)}) (end {fnum(kx)} {fnum(-ky)}) (stroke (width 0.15) (type solid)) (layer "F.SilkS") (uuid "{det_uuid(slug + "/ss1")}"))',
        f'\t(fp_line (start {fnum(kx)} {fnum(-ky)}) (end {fnum(kx)} {fnum(ky)}) (stroke (width 0.15) (type solid)) (layer "F.SilkS") (uuid "{det_uuid(slug + "/ss2")}"))',
        f'\t(fp_line (start {fnum(kx)} {fnum(ky)}) (end {fnum(-kx)} {fnum(ky)}) (stroke (width 0.15) (type solid)) (layer "F.SilkS") (uuid "{det_uuid(slug + "/ss3")}"))',
        f'\t(fp_line (start {fnum(-kx)} {fnum(ky)}) (end {fnum(-kx)} {fnum(-ky + kch)}) (stroke (width 0.15) (type solid)) (layer "F.SilkS") (uuid "{det_uuid(slug + "/ss4")}"))',
        f'\t(fp_line (start {fnum(-kx)} {fnum(-ky + kch)}) (end {fnum(-kx + kch)} {fnum(-ky)}) (stroke (width 0.15) (type solid)) (layer "F.SilkS") (uuid "{det_uuid(slug + "/ss5")}"))',
        # Courtyard keep-out rectangle
        f'\t(fp_rect (start {fnum(-cx)} {fnum(-cy)}) (end {fnum(cx)} {fnum(cy)}) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd") (uuid "{det_uuid(slug + "/crtyd")}"))',
        # Fab outer keep-out outline
        f'\t(fp_rect (start {fnum(-kx)} {fnum(-ky)}) (end {fnum(kx)} {fnum(ky)}) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab") (uuid "{det_uuid(slug + "/fab_out")}"))',
        # Inner DUT IC pocket outline on Dwgs.User with Pin-1 chamfer
        f'\t(fp_line (start {fnum(-bx + ch)} {fnum(-by)}) (end {fnum(bx)} {fnum(-by)}) (stroke (width 0.12) (type solid)) (layer "Dwgs.User") (uuid "{det_uuid(slug + "/ic1")}"))',
        f'\t(fp_line (start {fnum(bx)} {fnum(-by)}) (end {fnum(bx)} {fnum(by)}) (stroke (width 0.12) (type solid)) (layer "Dwgs.User") (uuid "{det_uuid(slug + "/ic2")}"))',
        f'\t(fp_line (start {fnum(bx)} {fnum(by)}) (end {fnum(-bx)} {fnum(by)}) (stroke (width 0.12) (type solid)) (layer "Dwgs.User") (uuid "{det_uuid(slug + "/ic3")}"))',
        f'\t(fp_line (start {fnum(-bx)} {fnum(by)}) (end {fnum(-bx)} {fnum(-by + ch)}) (stroke (width 0.12) (type solid)) (layer "Dwgs.User") (uuid "{det_uuid(slug + "/ic4")}"))',
        f'\t(fp_line (start {fnum(-bx)} {fnum(-by + ch)}) (end {fnum(-bx + ch)} {fnum(-by)}) (stroke (width 0.12) (type solid)) (layer "Dwgs.User") (uuid "{det_uuid(slug + "/ic5")}"))',
        # Pin-1 dot marker outside IC corner
        f'\t(fp_circle (center {fnum(-bx - 0.8)} {fnum(-by - 0.8)}) (end {fnum(-bx - 0.45)} {fnum(-by - 0.8)}) (stroke (width 0.15) (type solid)) (fill solid) (layer "F.SilkS") (uuid "{det_uuid(slug + "/p1dot")}"))',
    ]

    # 4x NPTH mounting holes
    holes = [("MH1", -mx, -my), ("MH2", mx, -my), ("MH3", mx, my), ("MH4", -mx, my)]
    for name, hx, hy in holes:
        lines.append(
            f'\t(pad "" np_thru_hole circle (at {fnum(hx)} {fnum(hy)}) (size {fnum(md)} {fnum(md)}) '
            f'(drill {fnum(md)}) (layers "*.Cu" "*.Mask") (uuid "{det_uuid(slug + "/" + name)}"))'
        )

    # 3D STEP model reference
    lines.extend([
        f'\t(model "${{FASTICSOCKET_3DMODEL_DIR}}/{slug}.step"',
        '\t\t(offset (xyz 0 0 0))',
        '\t\t(scale (xyz 1 1 1))',
        '\t\t(rotate (xyz 0 0 0))',
        '\t)',
        ')',
    ])
    return "\n".join(lines) + "\n"

def main():
    with open(os.path.join(SRC_REPO, "catalog.json"), "r", encoding="utf-8") as f:
        catalog = json.load(f)

    pkgs = catalog["packages"]
    rows = []
    for pkg in pkgs:
        slug = pkg["slug"]
        mod_path = os.path.join(PRETTY_DIR, f"{slug}.kicad_mod")
        with open(mod_path, "w", encoding="utf-8") as mf:
            mf.write(build_kicad_mod(pkg))

        src_step = os.path.join(SRC_REPO, pkg["step_file"])
        dst_step = os.path.join(SHAPES_DIR, f"{slug}.step")
        shutil.copy2(src_step, dst_step)
        actual_sha = hashlib.sha256(open(dst_step, "rb").read()).hexdigest()
        assert actual_sha == pkg["step_sha256"], f"SHA mismatch on {slug}"

        rows.append(
            f"| [{pkg['short_code']}]({pkg['canonical_url'].replace('step_library_v2', 'kicad_footprints_v1')}) | "
            f"{pkg['family']} | {pkg['pins']} | {pkg['body_x_mm']}×{pkg['body_y_mm']} | "
            f"{pkg['keepout_x_mm']}×{pkg['keepout_y_mm']} | 4× {pkg['mount_screw']} (Ø{pkg['mount_hole_d_mm']} @ {pkg['mount_pitch_x_mm']}×{pkg['mount_pitch_y_mm']}) | "
            f"[.kicad_mod](footprints/IC_Test_Socket_Keepout.pretty/{slug}.kicad_mod) · [.step](3dshapes/IC_Test_Socket_Keepout.3dshapes/{slug}.step) |"
        )

    # fp-lib-table snippet
    with open(os.path.join(OUT_REPO, "fp-lib-table"), "w", encoding="utf-8") as f:
        f.write(
            '(fp_lib_table\n'
            '  (version 7)\n'
            '  (lib (name "IC_Test_Socket_Keepout")(type "KiCad")'
            '(uri "${FASTICSOCKET_FP_DIR}/IC_Test_Socket_Keepout.pretty")'
            '(options "")(descr "54-package IC test socket mechanical keep-outs and mounting holes (MIT)"))\n'
            ')\n'
        )

    # MIT LICENSE
    shutil.copy2(os.path.join(SRC_REPO, "LICENSE"), os.path.join(OUT_REPO, "LICENSE"))

    # Copy catalog.json for traceability
    shutil.copy2(os.path.join(SRC_REPO, "catalog.json"), os.path.join(OUT_REPO, "catalog.json"))

    # README.md
    readme = f"""# KiCad IC Test Socket Keep-Out Footprints & 3D STEP Models (54 Packages, MIT)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25455169.svg)](https://doi.org/10.5281/zenodo.25455169) [![PyPI](https://img.shields.io/pypi/v/ic-test-socket-engineering-tools.svg)](https://pypi.org/project/ic-test-socket-engineering-tools/) [![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Ready-to-use **KiCad 8/9 `.pretty` footprint library** (`IC_Test_Socket_Keepout.pretty`) bundled with **54 matching AP214 3D STEP models** (`IC_Test_Socket_Keepout.3dshapes`) for preliminary IC test socket keep-out planning, mounting-hole placement, and enclosure clearance checks.

Maintained by **Fast IC Socket** ([fasticsocket.com/footprints](https://fasticsocket.com/footprints?utm_source=github&utm_medium=referral&utm_campaign=kicad_footprints_v1)) — custom IC test sockets, HTOL/burn-in sockets, room-temperature open/short continuity fixtures, and 4-wire Kelvin power sockets (`BGA`, `FCBGA`, `QFN`, `DFN`, `WSON`, `WLCSP`, `LGA`, `SOIC`, `TSSOP`, `QFP`, `TO-247-4L Kelvin`, `TOLL-8L`, `D2PAK-7L`, `LFPAK56`).

> **Engineering Notice:** Footprints in this library define **preliminary mechanical keep-out courtyards, IC pocket outlines, Pin-1 orientation markers, and 4× NPTH mounting holes** (`exclude_from_pos_files`, `exclude_from_bom`). They do **not** include live spring-probe copper pad arrays. Always verify exact probe coordinates, seating height, and housing tolerances against your released IC package outline drawing (POD) and PCB Gerber before fabrication.

## What Every Footprint Contains

- **`F.CrtYd`**: Socket keep-out courtyard (`keepout + 0.25 mm` margin per side)
- **`F.SilkS`**: Outer socket body outline with Pin-1 chamfer and Pin-1 dot marker
- **`F.Fab`**: Nominal mechanical footprint outline + package value label
- **`Dwgs.User`**: Inner DUT IC pocket outline with Pin-1 chamfer
- **`4× NPTH Pads`**: Unplated mounting through-holes (`M2`, `M2.5`, `M3`) at exact pitch and drill diameter from `catalog.json`
- **3D Model Link**: `${{FASTICSOCKET_3DMODEL_DIR}}/<slug>.step` pointing directly to the bundled AP214 `.step` solid

## Quick Setup in KiCad 8 / KiCad 9

1. Clone this repository:
   ```bash
   git clone https://github.com/uu0913199-dot/kicad-ic-test-socket-footprints.git
   ```
2. In KiCad → **Preferences → Configure Paths…**, add two path variables:
   - `FASTICSOCKET_FP_DIR` → `<clone_path>/footprints`
   - `FASTICSOCKET_3DMODEL_DIR` → `<clone_path>/3dshapes/IC_Test_Socket_Keepout.3dshapes`
3. In **Preferences → Manage Footprint Libraries…**, add `IC_Test_Socket_Keepout` pointing to:
   - `${{FASTICSOCKET_FP_DIR}}/IC_Test_Socket_Keepout.pretty`
   *(or import the included [`fp-lib-table`](fp-lib-table) entry directly).*

## Regenerating & Validating

```bash
python3 scripts/generate_kicad_pretty.py
python3 scripts/validate_kicad_mods.py
```

Zero external Python dependencies required.

## Companion Open-Source Resources

- **54-Package 3D STEP & 2D DXF Keep-Out Library (MIT)**: [ic-test-socket-3d-step-library](https://github.com/uu0913199-dot/ic-test-socket-3d-step-library) (listed in [`joanbono/awesome-kicad`](https://github.com/joanbono/awesome-kicad/pull/71))
- **Python CLI Engineering Calculators (MIT, PyPI `v1.3.0`)**: `pip install ic-test-socket-engineering-tools` (`socket-force-estimator`, `fcbga-warpage-calc`, `pcb-keepout-rfq`, `soic-cavity-matcher`) — [PyPI](https://pypi.org/project/ic-test-socket-engineering-tools/) · [GitHub](https://github.com/uu0913199-dot/ic-test-socket-engineering-tools)
- **Permanent Archives**: [CERN Zenodo DOI `10.5281/zenodo.25455169`](https://doi.org/10.5281/zenodo.25455169) · [Internet Archive Mirror](https://archive.org/details/fast-ic-socket-54pkg-cad-dataset-v1.0.0)
- **Interactive 3D Viewer & Calculators**: [fasticsocket.com/footprints](https://fasticsocket.com/footprints?utm_source=github&utm_medium=referral&utm_campaign=kicad_footprints_v1) · [fasticsocket.com/specs](https://fasticsocket.com/specs?utm_source=github&utm_medium=referral&utm_campaign=kicad_footprints_v1)

## Included Footprints ({len(pkgs)} Packages)

| Package | Family | Pins | Body (mm) | Keep-Out (mm) | Mounting Holes (mm) | KiCad Files |
|---|---|---:|---|---|---|---|
""" + "\n".join(rows) + """

## Contact & License

- **License**: [MIT](LICENSE)
- **Engineering / POD Review**: `sales@fasticsocket.com` (Bao'an District, Shenzhen, Guangdong, China)
- **Mutual NDA Template**: https://fasticsocket.com/api/public/mnda
"""
    with open(os.path.join(OUT_REPO, "README.md"), "w", encoding="utf-8") as rf:
        rf.write(readme)

    print(f"GENERATED {len(pkgs)} footprints + {len(pkgs)} STEP models in {OUT_REPO}")

if __name__ == "__main__":
    main()
