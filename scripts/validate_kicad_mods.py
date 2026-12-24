import glob
import os
import sys

OUT_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRETTY_DIR = os.path.join(OUT_REPO, "footprints", "IC_Test_Socket_Keepout.pretty")
SHAPES_DIR = os.path.join(OUT_REPO, "3dshapes", "IC_Test_Socket_Keepout.3dshapes")

mods = sorted(glob.glob(os.path.join(PRETTY_DIR, "*.kicad_mod")))
assert len(mods) == 54, f"Expected 54 .kicad_mod files, found {len(mods)}"

for m in mods:
    txt = open(m, "r", encoding="utf-8").read()
    # Check balanced parentheses ignoring quoted strings
    depth = 0
    in_str = False
    esc = False
    for ch in txt:
        if esc:
            esc = False
            continue
        if ch == "\\" and in_str:
            esc = True
            continue
        if ch == '"':
            in_str = not in_str
            continue
        if not in_str:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                assert depth >= 0, f"Negative paren depth in {m}"
    assert depth == 0 and not in_str, f"Unbalanced S-expr in {m} (depth={depth}, in_str={in_str})"
    assert txt.count("np_thru_hole circle") == 4, f"Expected 4 NPTH holes in {m}"
    assert '"F.CrtYd"' in txt and '"F.SilkS"' in txt and '"F.Fab"' in txt and '"Dwgs.User"' in txt, f"Missing layers in {m}"
    slug = os.path.basename(m).replace(".kicad_mod", "")
    step = os.path.join(SHAPES_DIR, f"{slug}.step")
    assert os.path.isfile(step) and os.path.getsize(step) > 500, f"Missing/empty STEP {step}"

print(f"VALIDATION PASSED: {len(mods)} .kicad_mod footprints + {len(mods)} matching AP214 .step solids.")
sys.exit(0)
