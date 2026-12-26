#!/usr/bin/env python3
"""Slice both FDM halves for the Sovol SV01 Pro, one G-code each, for the best surface. TEST PROJECT, water only.

No brim, no raft, no supports (owner 2026-12-26): only a skirt loop beside the part. Every downward face is a bridge of at most 5.7 mm or
a 0.3 mm step. Layers are 0.08 on the outer rounds, up to 0.16 on upright walls. The STLs are 0.15 taller to match Z_ADJUST -0.15.
Run after shells.py: ../../.venv/bin/python slice_halves.py BODEN7 DECKEL8"""
import json
import os
import re
import subprocess
import sys

import package as pk

PRINT = pk.MECH / "print"
QUALITY = {
    "layer_height": 0.12, "adaptive_layer_height_enabled": True, "adaptive_layer_height_variation": 0.04,
    "adaptive_layer_height_variation_step": 0.04, "adaptive_layer_height_threshold": 0.15,
    "support_enable": False, "adhesion_type": "skirt", "skirt_line_count": 3, "skirt_gap": 5,
    "speed_wall_0": 20, "speed_wall_x": 30, "speed_topbottom": 30, "speed_infill": 45, "speed_print": 40, "speed_travel": 120,
    "wall_line_count": 3, "infill_sparse_density": 30, "xy_offset_layer_0": -0.12,
    "z_seam_type": "back", "z_seam_corner": "z_seam_corner_none", "retraction_combing": "noskin",
    "bridge_settings_enabled": True, "bridge_wall_speed": 15, "bridge_skin_speed": 15, "bridge_fan_speed": 100,
    "cool_fan_full_layer": 3, "wall_overhang_angle": 40, "wall_overhang_speed_factors": "[60]",   # slow on the rounds near the bed
    "cool_min_layer_time": 12, "cool_min_speed": 10,
}
MOVE = re.compile(r"([GXYZEF])(-?[0-9.]+)")


def check(path) -> dict:
    """Read the G-code back: features used, extruding range after the purge, highest layer, time, filament."""
    text = path.read_text()
    body = text[text.index(";LAYER:0"):]
    x = y = z = e = 0.0
    part, xs, ys, zs, fil, kind = False, [], [], [], 0.0, ""
    for line in body.splitlines():
        if line.startswith(";TYPE:"):
            kind = line[6:]
        elif line.startswith("G92 E"):
            e = 0.0
        elif line.startswith(("G0", "G1")):
            v = dict((k, float(n)) for k, n in MOVE.findall(line.split(";")[0]))
            x, y, z = v.get("X", x), v.get("Y", y), v.get("Z", z)
            if "E" in v:
                if v["E"] > e and ("X" in v or "Y" in v):
                    fil += v["E"] - e
                    if kind != "SKIRT":
                        xs.append(x), ys.append(y), zs.append(z)
                e = v["E"]
    heights = sorted(set(zs))
    return {"types": sorted(set(re.findall(r"^;TYPE:(\S+)", body, re.M))), "x": [min(xs), max(xs)], "y": [min(ys), max(ys)],
            "z_max": max(zs), "layers": len(heights), "thinnest": round(min(b - a for a, b in zip(heights, heights[1:])), 3),
            "hours": round(float(re.findall(r";TIME_ELAPSED:([0-9.]+)", body)[-1]) / 3600, 2),
            "gram_pla": round(fil * 2.405 * 1.24 / 1000, 1), "bed_nozzle": re.findall(r"^M(?:190|109) S\d+", text, re.M)}


def main() -> None:
    env = dict(os.environ, Z_ADJUST="-0.15", EXTRA_JSON=json.dumps(QUALITY))
    for half, name in zip(("bottom", "top"), sys.argv[1:3]):
        out = PRINT / "cart_A" / f"{name}.gcode"
        subprocess.run(["bash", str(PRINT / "slice_sv01pro.sh"), str(pk.OUT / "print" / f"v2_{half}.stl"), str(out)], check=True, env=env)
        out.write_text(re.sub(r"^;MESH:.*/", ";MESH:", out.read_text(), flags=re.M))   # public repo: no local paths
        r = check(out)
        if set(r["types"]) & {"SUPPORT", "SUPPORT-INTERFACE", "BRIM", "RAFT"} or r["x"][0] < 5 or r["x"][1] > 275 or r["y"][0] < 5 or r["y"][1] > 235:
            raise SystemExit(f"{name}: unwanted feature or outside the bed: {r}")
        print(name, half, json.dumps(r))


if __name__ == "__main__":
    main()
