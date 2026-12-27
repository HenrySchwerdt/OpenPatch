"""Closed housings side by side: in-line design (left) and narrow study (right), same scale. TEST ONLY - water only, never on a person.
Run after both builds: /Applications/Blender.app/Contents/MacOS/Blender -b -P render_compare.py -- OUT.png [top|iso]"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = Path(__file__).resolve().parent.parent / "out"
bpy.ops.wm.read_factory_settings(use_empty=True)
for k, (folder, color) in enumerate((("cart_a_inline", (0.62, 0.62, 0.6)), ("cart_a_narrow", (0.25, 0.55, 0.62)))):
    files = [(OUT / folder / "print" / f"placed_{n}.stl", color) for n in ("bottom", "top")] + [(OUT / folder / "adapter.stl", (0.09, 0.09, 0.1))]
    for path, col in files:
        bpy.ops.wm.stl_import(filepath=str(path))
        ob = bpy.context.selected_objects[0]
        ob.rotation_euler, ob.location = (0, 0, math.pi / 2), (k * 62, 0, 0)      # head up
        mat = bpy.data.materials.new("m")
        mat.diffuse_color = (*col, 1)
        ob.data.materials.clear()
        ob.data.materials.append(mat)
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.show_object_outline = "STUDIO", "MATERIAL", True, False
scene.world = bpy.data.worlds.new("w")
sh.background_type, sh.background_color = "VIEWPORT", (1, 1, 1)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
cam.data.type, cam.data.ortho_scale, cam.data.clip_end = "ORTHO", 130, 1000
target = Vector((7, 40, 8))
top = "iso" not in ARGS
cam.location = target + (Vector((0, 0, 300)) if top else Vector((-90, -170, 170)))
cam.rotation_euler = (0, 0, 0) if top else (target - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam
scene.render.resolution_x, scene.render.resolution_y = 1600, 1150
scene.render.filepath = ARGS[0]
bpy.ops.render.render(write_still=True)
