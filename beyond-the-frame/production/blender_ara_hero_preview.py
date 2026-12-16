#!/usr/bin/env python3
"""Render a clean, full-body studio motion check for the Ara 3D hero GLB.

This is a technical identity/rig preview, not an episode scene.
"""
import bpy, math, os, sys
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if not args:
    raise SystemExit("Usage: blender -b --python blender_ara_hero_preview.py -- <hero.glb> <output.mp4>")
hero_path = os.path.abspath(args[0])
output_path = os.path.abspath(args[1] if len(args) > 1 else "/content/btf_hero_preview.mp4")
frames_dir = output_path + ".frames"
if not os.path.isfile(hero_path):
    raise SystemExit(f"GLB not found: {hero_path}")

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=hero_path)
imported = list(bpy.context.scene.objects)
if not imported:
    raise SystemExit("GLB import produced no objects")

# Measure the imported mesh in world space before changing any transforms.
mesh_objects = [o for o in imported if o.type == "MESH"]
if not mesh_objects:
    raise SystemExit("Imported GLB contains no mesh geometry")
points = []
for obj in mesh_objects:
    points.extend(obj.matrix_world @ Vector(corner) for corner in obj.bound_box)
min_v = Vector((min(p.x for p in points), min(p.y for p in points), min(p.z for p in points)))
max_v = Vector((max(p.x for p in points), max(p.y for p in points), max(p.z for p in points)))
center = (min_v + max_v) * 0.5
height = max(0.5, max_v.z - min_v.z)
width = max(0.5, max_v.x - min_v.x)
depth = max(0.5, max_v.y - min_v.y)

# GLB mesh and armature are separate scene roots. Move roots only so their
# relative transforms remain intact; moving every imported object breaks rigs.
roots = [o for o in imported if o.parent is None]
for obj in roots:
    obj.location.x -= center.x
    obj.location.y -= center.y
    obj.location.z -= min_v.z

armatures = [o for o in imported if o.type == "ARMATURE"]
actions = list(bpy.data.actions)
print("Imported objects:", len(imported), "mesh objects:", len(mesh_objects), "armatures:", len(armatures))
print("Available actions:", [a.name for a in actions])
if armatures and actions:
    arm = armatures[0]
    arm.animation_data_create()
    chosen = next((a for a in actions if "idle" in a.name.lower()), actions[0])
    arm.animation_data.action = chosen
    print("Assigned action:", chosen.name)

def material(name, color, roughness=0.75, metallic=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = roughness
    bs.inputs["Metallic"].default_value = metallic
    return m

floor_mat = material("Neutral warm-grey studio floor", (0.105, 0.105, 0.11), 0.88)
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.025))
floor = bpy.context.object
floor.name = "Neutral studio floor"
floor.data.materials.append(floor_mat)

def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

# Orthographic framing keeps the entire character visible and prevents props
# or perspective from being mistaken for defects in the model.
bpy.ops.object.camera_add(location=(0, -max(5.0, height * 3.4), height * 0.55))
camera = bpy.context.object
camera.name = "Full body identity-check camera"
camera.data.type = "ORTHO"
camera.data.ortho_scale = max(height * 1.28, width * 1.8, depth * 2.0)
aim(camera, (0, 0, height * 0.50))
scene = bpy.context.scene
scene.camera = camera

def area(name, location, power, color, size, target):
    bpy.ops.object.light_add(type="AREA", location=location)
    light = bpy.context.object
    light.name = name
    light.data.energy = power
    light.data.color = color
    light.data.shape = "DISK"
    light.data.size = size
    aim(light, target)

area("Large soft key", (-3.5, -4.0, height * 1.25), 900, (1.0, 0.83, 0.68), 4.0, (0, 0, height * 0.55))
area("Cool fill", (3.5, -2.0, height * 0.85), 650, (0.58, 0.72, 1.0), 3.5, (0, 0, height * 0.5))
area("Back rim", (0, 2.5, height * 1.1), 1000, (1.0, 0.48, 0.22), 3.0, (0, 0, height * 0.55))

scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 96
if hasattr(scene, "eevee"):
    scene.eevee.taa_render_samples = 16
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = os.path.join(frames_dir, "frame_")
scene.world.color = (0.055, 0.055, 0.065)
scene.view_settings.view_transform = "AgX"
scene.render.film_transparent = False
scene.frame_set(1)
os.makedirs(frames_dir, exist_ok=True)
bpy.ops.render.render(animation=True)
print("PREVIEW_FRAMES_RENDERED", frames_dir)
