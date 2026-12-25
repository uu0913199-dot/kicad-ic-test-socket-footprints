#!/usr/bin/env python3
"""Build KiCad 8/9/10 Plugin and Content Manager (PCM) v1.1.0 archive & custom repository index.

Zero external dependencies. Produces:
  - resources/icon.png (64x64 RGBA PNG, KiCad PCM spec)
  - metadata.json (repo root PCM metadata, schema https://go.kicad.org/pcm/schemas/v1)
  - dist/IC_Test_Socket_Keepout-KiCad-PCM-v1.1.0.zip (ready for PCM install & GitHub Release v1.1.0)
  - pcm/packages.json, pcm/resources.zip, pcm/repository.json (1-click Custom Repository URL for KiCad PCM)
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import struct
import zipfile
import zlib

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRETTY_SRC = os.path.join(REPO_ROOT, "footprints", "IC_Test_Socket_Keepout.pretty")
SHAPES_SRC = os.path.join(REPO_ROOT, "3dshapes", "IC_Test_Socket_Keepout.3dshapes")
DIST_DIR = os.path.join(REPO_ROOT, "dist")
PCM_DIR = os.path.join(REPO_ROOT, "pcm")
RES_DIR = os.path.join(REPO_ROOT, "resources")

IDENTIFIER = "com.github.uu0913199-dot.ic-test-socket-keepout"
VERSION = "1.1.0"
ZIP_NAME = f"IC_Test_Socket_Keepout-KiCad-PCM-v{VERSION}.zip"
RELEASE_DOWNLOAD_URL = (
    f"https://github.com/uu0913199-dot/kicad-ic-test-socket-footprints/releases/download/v{VERSION}/{ZIP_NAME}"
)
RAW_BASE = "https://raw.githubusercontent.com/uu0913199-dot/kicad-ic-test-socket-footprints/main/pcm"


def _png_chunk(tag: bytes, data: bytes) -> bytes:
    return (
        struct.pack(">I", len(data))
        + tag
        + data
        + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    )


def generate_icon_png_64() -> bytes:
    """Generate a crisp 64x64 RGBA IC test socket pogo-grid icon PNG."""
    w, h = 64, 64
    rows = []
    for y in range(h):
        row = bytearray([0])  # filter type 0
        for x in range(w):
            # Rounded dark slate housing (#0f172a) with cyan keep-out border (#22d3ee)
            # and golden 4x4 spring-probe grid (#fbbf24) + 4 corner M-screw holes
            in_outer = 4 <= x < 60 and 4 <= y < 60
            in_border = in_outer and (x in (4, 5, 58, 59) or y in (4, 5, 58, 59))
            # Pin-1 chamfer top-left
            if in_outer and (x - 4) + (y - 4) < 7:
                in_outer = False
                in_border = False
            elif in_outer and (x - 4) + (y - 4) in (7, 8):
                in_border = True

            # 4 corner mounting holes
            is_hole = any(
                (x - cx) ** 2 + (y - cy) ** 2 <= 9
                for cx, cy in ((11, 11), (52, 11), (52, 52), (11, 52))
            )
            # Inner IC cavity (18..45)
            in_cavity = 17 <= x <= 46 and 17 <= y <= 46
            in_cav_border = in_cavity and (x in (17, 46) or y in (17, 46))
            # 4x4 gold pogo pins inside cavity
            is_pin = any(
                (x - px) ** 2 + (y - py) ** 2 <= 4
                for px in (22, 29, 35, 41)
                for py in (22, 29, 35, 41)
            )

            if not in_outer:
                rgba = (0, 0, 0, 0)
            elif is_hole:
                rgba = (148, 163, 184, 255)
            elif in_border:
                rgba = (34, 211, 238, 255)
            elif is_pin:
                rgba = (251, 191, 36, 255)
            elif in_cav_border:
                rgba = (56, 189, 248, 255)
            elif in_cavity:
                rgba = (30, 41, 59, 255)
            else:
                rgba = (15, 23, 42, 255)
            row.extend(rgba)
        rows.append(bytes(row))

    raw = b"".join(rows)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", zlib.compress(raw, 9))
        + _png_chunk(b"IEND", b"")
    )


def base_metadata() -> dict:
    return {
        "$schema": "https://go.kicad.org/pcm/schemas/v1",
        "name": "IC Test Socket Keep-Out Footprints & 3D STEP",
        "description": "54 parametric IC test socket mechanical keep-out footprints (4x NPTH) and AP214 3D STEP models",
        "description_full": (
            "Preliminary mechanical keep-out courtyards (F.CrtYd), outer socket body outlines (F.SilkS, F.Fab), "
            "inner DUT IC pockets (Dwgs.User), Pin-1 chamfers, 4x NPTH mounting holes (M2, M2.5, M3), and 54 "
            "matching AP214 3D STEP solids across BGA, FCBGA, eMMC/UFS, LGA, QFN, LFCSP, DFN, WSON, WLCSP, LQFP, "
            "TQFP, SOIC, TSSOP, PLCC/CLCC, SiP, TO-247-4L Kelvin, TOLL-8L, D2PAK-7L, and LFPAK56 IC test sockets. "
            "Verify final coordinates against your released package outline drawing (POD) before fabrication."
        ),
        "identifier": IDENTIFIER,
        "type": "library",
        "author": {
            "name": "Fast IC Socket Engineering",
            "contact": {
                "web": "https://fasticsocket.com/footprints",
                "email": "sales@fasticsocket.com",
            },
        },
        "maintainer": {
            "name": "Fast IC Socket Engineering",
            "contact": {
                "web": "https://fasticsocket.com/footprints",
                "email": "sales@fasticsocket.com",
            },
        },
        "license": "MIT",
        "resources": {
            "homepage": "https://fasticsocket.com/footprints",
            "repository": "https://github.com/uu0913199-dot/kicad-ic-test-socket-footprints",
            "Zenodo DOI": "https://doi.org/10.5281/zenodo.25623467",
        },
        "tags": [
            "footprints",
            "3d-models",
            "test-socket",
            "keepout",
            "bga",
            "qfn",
        ],
    }


def main() -> None:
    os.makedirs(DIST_DIR, exist_ok=True)
    os.makedirs(PCM_DIR, exist_ok=True)
    os.makedirs(RES_DIR, exist_ok=True)

    icon_bytes = generate_icon_png_64()
    icon_path = os.path.join(RES_DIR, "icon.png")
    with open(icon_path, "wb") as f:
        f.write(icon_bytes)

    zip_meta = base_metadata()
    zip_meta["versions"] = [
        {
            "version": VERSION,
            "status": "stable",
            "kicad_version": "8.0",
        }
    ]
    meta_json_bytes = (json.dumps(zip_meta, indent=2) + "\n").encode("utf-8")
    with open(os.path.join(REPO_ROOT, "metadata.json"), "wb") as f:
        f.write(meta_json_bytes)

    pcm_3d_var = f"${{KICAD8_3RD_PARTY}}/3dmodels/{IDENTIFIER}/IC_Test_Socket_Keepout.3dshapes"
    pcm_zip_path = os.path.join(DIST_DIR, ZIP_NAME)
    install_size = 0
    mod_count = 0
    step_count = 0

    with zipfile.ZipFile(pcm_zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.writestr("metadata.json", meta_json_bytes)
        install_size += len(meta_json_bytes)

        zf.writestr("resources/icon.png", icon_bytes)
        install_size += len(icon_bytes)

        for fn in sorted(os.listdir(PRETTY_SRC)):
            if not fn.endswith(".kicad_mod"):
                continue
            raw_mod = open(os.path.join(PRETTY_SRC, fn), "r", encoding="utf-8").read()
            pcm_mod = raw_mod.replace("${FASTICSOCKET_3DMODEL_DIR}", pcm_3d_var).encode("utf-8")
            zf.writestr(f"footprints/IC_Test_Socket_Keepout.pretty/{fn}", pcm_mod)
            install_size += len(pcm_mod)
            mod_count += 1

        for fn in sorted(os.listdir(SHAPES_SRC)):
            if not fn.endswith(".step"):
                continue
            step_bytes = open(os.path.join(SHAPES_SRC, fn), "rb").read()
            zf.writestr(f"3dmodels/IC_Test_Socket_Keepout.3dshapes/{fn}", step_bytes)
            install_size += len(step_bytes)
            step_count += 1

    assert mod_count == 54, f"Expected 54 .kicad_mod, got {mod_count}"
    assert step_count == 54, f"Expected 54 .step, got {step_count}"

    dl_bytes = open(pcm_zip_path, "rb").read()
    dl_sha256 = hashlib.sha256(dl_bytes).hexdigest()
    dl_size = len(dl_bytes)

    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    utc_str = now.strftime("%Y-%m-%d %H:%M:%S")
    utc_ts = int(now.timestamp())

    pkg_entry = base_metadata()
    pkg_entry["versions"] = [
        {
            "version": VERSION,
            "status": "stable",
            "kicad_version": "8.0",
            "download_sha256": dl_sha256,
            "download_size": dl_size,
            "download_url": RELEASE_DOWNLOAD_URL,
            "install_size": install_size,
        }
    ]
    packages_bytes = (json.dumps({"packages": [pkg_entry]}, indent=2) + "\n").encode("utf-8")
    packages_path = os.path.join(PCM_DIR, "packages.json")
    with open(packages_path, "wb") as f:
        f.write(packages_bytes)
    packages_sha = hashlib.sha256(packages_bytes).hexdigest()

    res_zip_path = os.path.join(PCM_DIR, "resources.zip")
    with zipfile.ZipFile(res_zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as rzf:
        rzf.writestr(f"{IDENTIFIER}/icon.png", icon_bytes)
    res_zip_bytes = open(res_zip_path, "rb").read()
    res_zip_sha = hashlib.sha256(res_zip_bytes).hexdigest()

    repo_index = {
        "$schema": "https://go.kicad.org/pcm/schemas/v1",
        "name": "Fast IC Socket Open KiCad Libraries (MIT)",
        "maintainer": {
            "name": "Fast IC Socket Engineering",
            "contact": {
                "web": "https://fasticsocket.com/footprints",
                "email": "sales@fasticsocket.com",
            },
        },
        "packages": {
            "url": f"{RAW_BASE}/packages.json",
            "sha256": packages_sha,
            "update_time_utc": utc_str,
            "update_timestamp": utc_ts,
        },
        "resources": {
            "url": f"{RAW_BASE}/resources.zip",
            "sha256": res_zip_sha,
            "update_time_utc": utc_str,
            "update_timestamp": utc_ts,
        },
    }
    with open(os.path.join(PCM_DIR, "repository.json"), "w", encoding="utf-8") as f:
        json.dump(repo_index, f, indent=2)
        f.write("\n")

    print(
        f"BUILT_PCM_OK zip={pcm_zip_path} size={dl_size} install_size={install_size} "
        f"sha256={dl_sha256[:16]}... mods={mod_count} steps={step_count}"
    )


if __name__ == "__main__":
    main()
