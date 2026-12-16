#!/usr/bin/env python3
"""Render a short Blender previs using the Ara 3D Gen rigged GLB candidate.

This is a technical character-motion preview, not the finished Episode 01.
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
for datablocks in (bpy.data.materials, bpy.data.curves, bpy.data.meshes, bpy.data.cameras, bpy.data.lights):
    pass

before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=hero_path)
imported = [o for o in bpy.data.objects if o not in before]
if not imported:
    raise SystemExit("GLB import produced no objects")

# Centre the imported character and place its lowest point on the ground.
verts = []
for obj in imported:
    if obj.type == "MESH":
        for corner in obj.bound_box:
            verts.append(obj.matrix_world @ Vector(corner))
if not verts:
    raise SystemExit("Imported GLB contains no mesh geometry")
min_v = Vector((min(v.x for v in verts), min(v.y for v in verts), min(v.z for v in verts)))
max_v = Vector((max(v.x for v in verts), max(v.y for v in verts), max(v.z for v in verts)))
centre_x = (min_v.x + max_v.x) / 2
centre_y = (min_v.y + max_v.y) / 2
for obj in imported:
    obj.location.x -= centre_x
    obj.location.y -= centre_y
    obj.location.z -= min_v.z

armatures = [o for o in imported if o.type == "ARMATURE"]
actions = list(bpy.data.actions)
print("Imported objects:", len(imported), "armatures:", len(armatures))
print("Available actions:", [a.name for a in actions[:30]])
if armatures and actions:
    arm = armatures[0]
    arm.animation_data_create()
    # Prefer a natural idle/walk clip when present, otherwise use the first imported clip.
    chosen = next((a for a in actions if any(k in a.name.lower() for k in ("idle", "walk", "look"))), actions[0])
    arm.animation_data.action = chosen
    print("Assigned action:", chosen.name)

def mat(name, color, metallic=0.0, roughness=0.7, emission=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Metallic"].default_value = metallic
    bs.inputs["Roughness"].default_value = roughness
    if emission:
        if "Emission Color" in bs.inputs:
            bs.inputs["Emission Color"].default_value = (*emission, 1)
        if "Emission Strength" in bs.inputs:
            bs.inputs["Emission Strength"].default_value = strength
    return m

sand = mat("Desert dusk", (0.15, 0.095, 0.055), roughness=0.95)
stone = mat("Ancient sandstone", (0.12, 0.105, 0.085), roughness=0.9)
brass = mat("Antique brass", (0.45, 0.25, 0.07), metallic=0.72, roughness=0.28)
cyan = mat("Compass cyan glow", (0.01, 0.18, 0.32), metallic=0.25, roughness=0.25, emission=(0.01, 0.4, 1.0), strength=3.5)
gold = mat("Portal amber", (0.38, 0.16, 0.035), metallic=0.4, roughness=0.3, emission=(1.0, 0.28, 0.025), strength=2.2)

# Ground and distant silhouettes.
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -0.06))
ground = bpy.context.object
ground.name = "Desert floor"
ground.data.materials.append(sand)

for x, y, height in [(-4, 4, 2.7), (4, 5, 3.4), (-6, 7, 2.0), (6, 8, 2.4)]:
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.0, radius2=0.05, depth=height, location=(x, y, height/2))
    bpy.context.object.name = "Distant pyramid silhouette"
    bpy.context.object.data.materials.append(stone)

# Ancient vertical portal behind the character.
portal_center = (0, 3.0, 1.55)
bpy.ops.mesh.primitive_torus_add(major_radius=1.55, minor_radius=0.11, major_segments=64, minor_segments=12,
                                 location=portal_center, rotation=(math.radians(90), 0, 0))
portal = bpy.context.object
portal.name = "Ancient portal ring"
portal.data.materials.append(brass)
bpy.ops.mesh.primitive_torus_add(major_radius=1.38, minor_radius=0.055, major_segments=64, minor_segments=10,
                                 location=(0, 2.92, 1.55), rotation=(math.radians(90), 0, 0))
inner = bpy.context.object
inner.name = "Cyan portal energy"
inner.data.materials.append(cyan)
inner.rotation_euler[1] = 0
inner.keyframe_insert(data_path="rotation_euler", frame=1)
inner.rotation_euler[1] = math.radians(160)
inner.keyframe_insert(data_path="rotation_euler", frame=72)

# Foreground compass prop.
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.38, depth=0.09, location=(0, -1.55, 0.12))
compass = bpy.context.object
compass.name = "Antique compass"
compass.data.materials.append(brass)
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.29, depth=0.025, location=(0, -1.55, 0.18))
face = bpy.context.object
face.name = "Compass cyan face"
face.data.materials.append(cyan)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -1.55, 0.22))
needle = bpy.context.object
needle.name = "Compass needle"
needle.dimensions = (0.035, 0.48, 0.025)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
needle.data.materials.append(gold)
needle.rotation_euler[2] = math.radians(20)
needle.keyframe_insert(data_path="rotation_euler", frame=1)
needle.rotation_euler[2] = math.radians(155)
needle.keyframe_insert(data_path="rotation_euler", frame=72)

def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

# Camera dolly/orbit.
bpy.ops.object.camera_add(location=(3.8, -7.8, 2.8))
camera = bpy.context.object
camera.name = "Hero preview camera"
camera.data.lens = 48
scene = bpy.context.scene
scene.camera = camera
# Frame the complete character from its measured bounds rather than assuming a fixed height.
char_height = max(1.0, max_v.z - min_v.z)
target = (0, 0, char_height * 0.52)
camera.data.lens = 42
camera.location = (char_height * 0.12, -char_height * 3.25, char_height * 0.72)
aim(camera, target)
camera.keyframe_insert(data_path="location", frame=1)
camera.location = (char_height * 0.32, -char_height * 3.05, char_height * 0.82)
aim(camera, target)
camera.keyframe_insert(data_path="location", frame=72)

def area(name, location, power, color, size, target):
    bpy.ops.object.light_add(type="AREA", location=location)
    light = bpy.context.object
    light.name = name
    light.data.energy = power
    light.data.color = color
    light.data.shape = "DISK"
    light.data.size = size
    aim(light, target)

area("Cool key", (0, -4, 6), 1150, (0.28, 0.5, 1.0), 5, (0, 0, 1))
area("Warm portal rim", (0, 2.2, 4), 950, (1.0, 0.34, 0.08), 3, (0, 0, 1.2))
area("Side fill", (-4, -1, 3), 500, (0.2, 0.34, 0.7), 3, (0, 0, 1))

scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 72
# Keep CI previews deterministic and fast; this is a motion/continuity check.
if hasattr(scene, "eevee"):
    scene.eevee.taa_render_samples = 8

scene.render.image_settings.file_format = "PNG"
scene.render.filepath = os.path.join(frames_dir, "frame_")
scene.world.color = (0.008, 0.012, 0.025)
scene.view_settings.view_transform = "AgX"
scene.render.film_transparent = False
scene.frame_set(1)
os.makedirs(frames_dir, exist_ok=True)
bpy.ops.render.render(animation=True)
print("PREVIEW_FRAMES_RENDERED", frames_dir)
