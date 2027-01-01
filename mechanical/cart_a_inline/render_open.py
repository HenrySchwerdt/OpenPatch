"""Open view of the in-line design: bottom half plus coloured parts, top half taken off. TEST ONLY - water only, never on a person.
Run after build.py: /Applications/Blender.app/Contents/MacOS/Blender -b -P render_open.py -- OUT.png [top|iso] [without,these,parts] [output folder]"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:]
SRC = Path(__file__).resolve().parent.parent / "out" / (ARGS[3] if len(ARGS) > 3 else "cart_a_inline")
OUT, VIEW, SKIP = ARGS[0], (ARGS[1:] or ["top"])[0], (ARGS[2].split(",") if len(ARGS) > 2 else [])
COLOR = {"rod": (0.9, 0.25, 0.1), "gear": (0.95, 0.65, 0.1), "pinion": (0.95, 0.65, 0.1), "bearing": (0.1, 0.55, 0.9), "pusher": (0.55, 0.15, 0.65),
         "cell": (0.15, 0.6, 0.3), "board": (0.02, 0.22, 0.1), "motor": (0.4, 0.42, 0.45), "gearhead": (0.6, 0.62, 0.65), "stopper": (0.08, 0.08, 0.09),
         "cartridge_glass": (0.75, 0.87, 0.95), "cartridge_cap": (0.7, 0.72, 0.75), "tmag": (0.9, 0.1, 0.4), "usb_c": (0.75, 0.76, 0.8), "radio": (0.1, 0.1, 0.45), "cell_sheet": (0.95, 0.85, 0.3), "leads_motor": (0.85, 0.1, 0.1), "leads_cell": (1.0, 0.45, 0.05), "lock_ball": (0.1, 0.35, 0.95), "lock_pin": (0.1, 0.35, 0.95),
         "bottom": (0.82, 0.8, 0.76)}

bpy.ops.wm.read_factory_settings(use_empty=True)
files = [("bottom", SRC / "print" / "placed_bottom.stl")] + [(f.stem.split("__")[1], f) for f in sorted(SRC.glob("part__*.stl"))]
for name, path in files:
    if name.startswith("ko_") or name in ("water", *SKIP):
        continue
    bpy.ops.wm.stl_import(filepath=str(path))
    ob = bpy.context.selected_objects[0]
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*COLOR.get(name, (0.3, 0.32, 0.36)), 1)
    ob.data.materials.clear()
    ob.data.materials.append(mat)
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.show_object_outline = "STUDIO", "MATERIAL", True, True
scene.world = bpy.data.worlds.new("w")
sh.background_type, sh.background_color = "VIEWPORT", (1, 1, 1)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
cam.data.type, cam.data.ortho_scale, cam.data.clip_end = "ORTHO", 80, 1000
target = Vector((36, 23, 8))
cam.location = target + (Vector((0, 0, 200)) if VIEW == "top" else Vector((-90, -110, 130)))
cam.rotation_euler = (0, 0, 0) if VIEW == "top" else (target - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam
scene.render.resolution_x, scene.render.resolution_y = 1600, 1100
scene.render.filepath = OUT
bpy.ops.render.render(write_still=True)
