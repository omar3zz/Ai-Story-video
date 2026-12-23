"""Build a reproducible MPFB2 + Rigify base-human prototype for Beyond the Frame.

This is deliberately a BASE-MESH/RIG prototype, not the approved dressed hero.
The outfit, hair asset, backpack and compass are separate production tasks.
Run inside Blender 4.2+ after MPFB2 and Rigify are installed.
"""
import bpy
import json
import math
import os
from mathutils import Vector
# MPFB2 is installed as a Blender 4.2 extension, so its import namespace
# includes the extension repository identifier (not the legacy add-on name).
try:
    from bl_ext.btf_local.mpfb.services.humanservice import HumanService
    from bl_ext.btf_local.mpfb.services.rigservice import RigService
    from bl_ext.btf_local.mpfb.services.systemservice import SystemService
except ImportError:
    # Allow local development installs that expose MPFB2 as a top-level package.
    from mpfb.services.humanservice import HumanService
    from mpfb.services.rigservice import RigService
    from mpfb.services.systemservice import SystemService

OUT = os.environ.get("BTF_OUT", os.path.abspath("artifacts/hero-mpfb2"))  # deterministic CI output folder
os.makedirs(OUT, exist_ok=True)

def look_at(obj, point):
    direction = Vector(point) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

# Start from a clean scene.
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

# Blender 4.2 does not bundle Rigify in every binary distribution. The CI
# workflow installs the matching 4.2 add-on source; explicitly enable it here.
try:
    bpy.ops.preferences.addon_enable(module="rigify")
except Exception as exc:
    print(f"BTF_RIGIFY_ENABLE_WARNING={exc}")
if not SystemService.check_for_rigify():
    raise RuntimeError("Rigify is unavailable; install the Blender 4.2 Rigify add-on before building")

# MPFB2 creates the editable human basemesh. Keep defaults deterministic.
human = HumanService.create_human(
    mask_helpers=True,
    detailed_helpers=True,
    extra_vertex_groups=True,
    feet_on_ground=True,
    scale=0.1
)
if human is None or human.type != "MESH" or len(human.data.vertices) < 1000:
    raise RuntimeError("MPFB2 did not produce a valid human basemesh")
human.name = "BTF_Explorer_BaseMesh"

# A neutral clay/skin placeholder material makes the prototype readable.
mat = bpy.data.materials.new("BTF_Explorer_Skin_Blockout")
mat.diffuse_color = (0.38, 0.22, 0.16, 1.0)
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
if bsdf:
    bsdf.inputs["Base Color"].default_value = (0.38, 0.22, 0.16, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.72
if len(human.data.materials) == 0:
    human.data.materials.append(mat)
else:
    human.data.materials[0] = mat

# Fit the MPFB2 human metarig, import weights, then generate the Rigify control rig.
metarig = HumanService.add_builtin_rig(human, "rigify.human_toes", import_weights=True)
if metarig is None or metarig.type != "ARMATURE":
    raise RuntimeError("MPFB2 failed to create a Rigify metarig")
rig = RigService.generate_rigify_rig(metarig, name="BTF_Explorer_Rig", meta_rig_action="hide")
if rig is None or rig.type != "ARMATURE":
    raise RuntimeError("Rigify rejected the MPFB2 metarig or failed to generate a rig")
if not any(m.type == "ARMATURE" and m.object == rig for m in human.modifiers):
    raise RuntimeError("Human basemesh is not bound to the generated Rigify armature")


# ---------------------------------------------------------------------------
# Procedural costume / prop blockout. These pieces are deliberately labeled
# as visual prototypes: they are parented to the rig root for turntable review,
# not skinned to body bones and not approved for acting/deformation shots.
# ---------------------------------------------------------------------------
def make_mat(name, color, roughness=0.78, metallic=0.0):
    material = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1.0)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    if shader:
        shader.inputs["Base Color"].default_value = (*color, 1.0)
        shader.inputs["Roughness"].default_value = roughness
        shader.inputs["Metallic"].default_value = metallic
    return material

jacket_mat = make_mat("BTF_Dark_Walnut_Travel_Jacket", (0.105, 0.052, 0.026))
shirt_mat = make_mat("BTF_Charcoal_Undershirt", (0.025, 0.032, 0.041))
trouser_mat = make_mat("BTF_Olive_Cargo_Trousers", (0.105, 0.125, 0.075))
boot_mat = make_mat("BTF_Dark_Expedition_Boots", (0.025, 0.022, 0.019))
hair_mat = make_mat("BTF_Black_Hair_Blockout", (0.012, 0.009, 0.008))
leather_mat = make_mat("BTF_Backpack_Leather", (0.065, 0.035, 0.02))
brass_mat = make_mat("BTF_Aged_Brass", (0.48, 0.29, 0.085), 0.34, 0.72)
watch_mat = make_mat("BTF_Watch_Dark_Steel", (0.07, 0.08, 0.09), 0.3, 0.65)

def attach(obj, name, material, location, scale, bevel=0.0):
    obj.name = name
    obj.location = location
    obj.scale = scale
    if material:
        obj.data.materials.append(material)
    if bevel and obj.type == "MESH":
        mod = obj.modifiers.new("Soft_Edges", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        obj.modifiers.new("Weighted_Normals", "WEIGHTED_NORMAL")
    obj.parent = rig
    return obj

def uv_piece(name, material, location, scale):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=location)
    return attach(bpy.context.object, name, material, location, scale)

def cube_piece(name, material, location, scale, bevel=0.04):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    return attach(bpy.context.object, name, material, location, scale, bevel)

def cylinder_piece(name, material, location, radius, depth, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=radius, depth=depth, location=location, rotation=rotation)
    return attach(bpy.context.object, name, material, location, (1, 1, 1), 0.012)

# MPFB2 human dimensions are derived from the actual generated mesh.
bpy.context.view_layer.update()
human_corners = [human.matrix_world @ Vector(c) for c in human.bound_box]
h_min = Vector((min(v.x for v in human_corners), min(v.y for v in human_corners), min(v.z for v in human_corners)))
h_max = Vector((max(v.x for v in human_corners), max(v.y for v in human_corners), max(v.z for v in human_corners)))
h = h_max.z - h_min.z
cx = (h_min.x + h_max.x) * 0.5
cy = (h_min.y + h_max.y) * 0.5
# Conservative stylized overlays around the base mesh; these are not fitted garments.
uv_piece("Costume_Jacket_Torso_Blockout", jacket_mat, (cx, cy, h_min.z + h * 0.69), (h * 0.17, h * 0.105, h * 0.19))
uv_piece("Costume_Undershirt_Blockout", shirt_mat, (cx, cy - h * 0.006, h_min.z + h * 0.69), (h * 0.105, h * 0.112, h * 0.18))
for side, label in [(-1, "L"), (1, "R")]:
    uv_piece(f"Cargo_Trouser_{label}_Blockout", trouser_mat, (cx + side * h * 0.075, cy, h_min.z + h * 0.31), (h * 0.067, h * 0.075, h * 0.24))
    uv_piece(f"Expedition_Boot_{label}_Blockout", boot_mat, (cx + side * h * 0.075, cy - h * 0.035, h_min.z + h * 0.045), (h * 0.072, h * 0.13, h * 0.055))
# Tousled-hair silhouette and rear expedition pack.
uv_piece("Hair_Cap_Blockout", hair_mat, (cx, cy, h_min.z + h * 0.925), (h * 0.105, h * 0.095, h * 0.065))
for i, dx in enumerate([-0.045, -0.015, 0.02, 0.05]):
    uv_piece(f"Hair_Lock_{i+1}", hair_mat, (cx + dx * h, cy - h * 0.055, h_min.z + h * 0.955), (h * 0.025, h * 0.045, h * 0.04))
cube_piece("Expedition_Backpack_Blockout", leather_mat, (cx, cy + h * 0.12, h_min.z + h * 0.66), (h * 0.22, h * 0.12, h * 0.29), 0.055)
# Watch and brass compass as visible review props (not hand-gripped/animated).
cylinder_piece("Left_Wrist_Watch_Blockout", watch_mat, (cx - h * 0.20, cy - h * 0.015, h_min.z + h * 0.57), h * 0.027, h * 0.018, (math.pi / 2, 0, 0))
cylinder_piece("Brass_Compass_Blockout", brass_mat, (cx + h * 0.20, cy - h * 0.075, h_min.z + h * 0.52), h * 0.052, h * 0.025, (math.pi / 2, 0, 0))
print("BTF_COSTUME_BLOCKOUT=created jacket shirt cargo trousers boots hair backpack watch compass; root-parented prototype only")

# Derive bounds for camera framing; do not assume a fixed MPFB2 scale.
bpy.context.view_layer.update()
corners = [human.matrix_world @ Vector(c) for c in human.bound_box]
min_z = min(v.z for v in corners)
max_z = max(v.z for v in corners)
height = max_z - min_z
if height < 1.0:
    raise RuntimeError(f"Unexpected human height: {height:.3f}")
center = Vector((0.0, 0.0, (min_z + max_z) / 2.0))

# Ground plane and neutral studio.
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, min_z - 0.025))
ground = bpy.context.object
ground.name = "Studio_Ground"
ground_mat = bpy.data.materials.new("Studio_Matte")
ground_mat.diffuse_color = (0.035, 0.045, 0.06, 1)
ground.data.materials.append(ground_mat)

world = bpy.context.scene.world
world.color = (0.12, 0.12, 0.12)
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.12, 0.14, 0.18, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.45

def area_light(name, location, energy, size):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.shape = "DISK"
    data.size = size
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    look_at(obj, center)
    return obj

area_light("Key_Softbox", (4, -4, max_z + 1.5), 650, 4.0)
area_light("Fill_Softbox", (-4, -2, max_z * 0.65), 300, 3.5)
area_light("Rim_Softbox", (1.5, 3, max_z + 0.5), 850, 3.0)

cam_data = bpy.data.cameras.new("Turntable_Camera")
cam = bpy.data.objects.new("Turntable_Camera", cam_data)
bpy.context.collection.objects.link(cam)
cam.location = (3.4, -6.5, center.z + height * 0.22)
look_at(cam, center)
cam.data.lens = 52
scene = bpy.context.scene
scene.camera = cam
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.eevee.taa_render_samples = 32
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "Medium High Contrast"
scene.render.fps = 24

# Render a slow 4-second turntable by rotating the rig root.
scene.frame_start = 1
scene.frame_end = 96
rig.rotation_mode = "XYZ"
rig.rotation_euler.z = 0.0
rig.keyframe_insert(data_path="rotation_euler", frame=1, index=2)
rig.rotation_euler.z = math.radians(360)
rig.keyframe_insert(data_path="rotation_euler", frame=97, index=2)
for fc in rig.animation_data.action.fcurves if rig.animation_data and rig.animation_data.action else []:
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"

# Export editable source and rigged interchange asset.
blend_path = os.path.join(OUT, "BTF_Explorer_BASE_RIG_PROTOTYPE.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_path)

bpy.ops.object.select_all(action="DESELECT")
human.select_set(True)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
glb_path = os.path.join(OUT, "BTF_Explorer_BASE_RIG_PROTOTYPE.glb")
bpy.ops.export_scene.gltf(
    filepath=glb_path,
    export_format="GLB",
    use_selection=True,
    export_animations=True
)

frames_dir = os.path.join(OUT, "frames")
os.makedirs(frames_dir, exist_ok=True)
scene.render.filepath = os.path.join(frames_dir, "frame_")
for frame in range(1, 97):
    scene.frame_set(frame)
    scene.render.filepath = os.path.join(frames_dir, f"frame_{frame:04d}.png")
    bpy.ops.render.render(write_still=True)

report = {
    "status": "BASE_RIG_PROTOTYPE_CREATED",
    "approval": "NOT_APPROVED_FOR_EPISODE_USE",
    "blender": bpy.app.version_string,
    "mesh": human.name,
    "vertices": len(human.data.vertices),
    "armature": rig.name,
    "height": round(height, 4),
    "files": [os.path.basename(blend_path), os.path.basename(glb_path)],
    "not_yet_created": ["final_face_identity", "hair_asset", "travel_jacket", "utility_trousers", "boots", "backpack", "watch", "brass_compass", "turnaround_approval"]
}
with open(os.path.join(OUT, "build-report.json"), "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)
print("BTF_HERO_BUILD=" + json.dumps(report, ensure_ascii=False, sort_keys=True))

# CI rebuild trigger: validate the corrected official Rigify installation path.
