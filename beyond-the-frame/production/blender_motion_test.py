import bpy, math, random
from mathutils import Vector
from math import radians

# Beyond the Frame — Episode 01 motion-test scene
# Procedural blocking / previs, not the final hero asset.
random.seed(17)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)

scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE_NEXT' if hasattr(bpy.types, 'BLENDER_EEVEE_NEXT') else 'BLENDER_EEVEE'
scene.render.resolution_x=540; scene.render.resolution_y=960; scene.render.resolution_percentage=100
scene.render.fps=24; scene.frame_start=1; scene.frame_end=144
scene.render.image_settings.file_format='PNG'
scene.render.film_transparent=False
scene.world.color=(0.004,0.008,0.02)

def mat(name, color, metallic=0.0, rough=0.6, emission=None, strength=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Metallic'].default_value=metallic; bs.inputs['Roughness'].default_value=rough
    if emission:
        if 'Emission Color' in bs.inputs: bs.inputs['Emission Color'].default_value=(*emission,1)
        elif 'Emission' in bs.inputs: bs.inputs['Emission'].default_value=(*emission,1)
        if 'Emission Strength' in bs.inputs: bs.inputs['Emission Strength'].default_value=strength
    return m
sand=mat('Midnight bronze sand',(0.12,0.075,0.045),rough=.95)
dark=mat('Explorer charcoal cloth',(0.018,0.025,0.04),rough=.92)
leather=mat('Worn expedition leather',(0.075,0.038,0.022),rough=.82)
skin=mat('Warm olive skin',(0.28,0.14,0.085),rough=.8)
brass=mat('Antique compass brass',(0.42,0.22,0.055),metallic=.78,rough=.28)
cyan=mat('Portal cyan',(0.005,.22,.42),metallic=.25,rough=.25,emission=(.01,.45,1),strength=5)
gold=mat('Portal gold',(0.5,.18,.015),metallic=.5,rough=.3,emission=(1,.24,.015),strength=3)
stone=mat('Ancient dark stone',(.035,.045,.065),rough=.95)

def smooth(obj, material):
    if material: obj.data.materials.append(material)
    if obj.type=='MESH':
        for p in obj.data.polygons: p.use_smooth=True
    return obj
def uv(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; return smooth(o,material)
def cube(name, loc, scale, material, bevel=.08):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod=o.modifiers.new('Soft worn edges','BEVEL'); mod.width=bevel; mod.segments=2
    return smooth(o,material)
def cyl(name, loc, radius, depth, material, rot=(0,0,0), vertices=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc, rotation=rot)
    return smooth(bpy.context.object,material)
def torus(name, loc, major, minor, material, rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=64, minor_segments=12, location=loc, rotation=rot)
    return smooth(bpy.context.object,material)
def point(o, target): o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name, loc, power, color, size, target):
    bpy.ops.object.light_add(type='AREA', location=loc); l=bpy.context.object; l.name=name
    l.data.energy=power; l.data.color=color; l.data.shape='DISK'; l.data.size=size; point(l,target); return l

# rolling desert ground and dune mounds
cube('Desert ground',(0,0,-.42),(24,28,.7),sand,0)
for i in range(16):
    x=random.uniform(-10,10); y=random.uniform(-8,10)
    o=uv('Soft dune',(x,y,-.28),(random.uniform(1.4,3.4),random.uniform(1.2,3.2),random.uniform(.25,.7)),sand)

# distant ruined pillars
for x,y,h in [(-5,4,3.8),(5,5,5.2),(-6,-1,2.4),(6,-2,3.1)]:
    cube('Broken ruin pillar',(x,y,h/2-.15),(.8,.9,h),stone,.12)
    cube('Broken capital',(x,y,h-.2),(1.2,1.2,.35),stone,.08)

# portal ring in background, facing camera
portal_center=(0,3.2,3.0)
torus('Ancient portal outer brass',portal_center,2.15,.13,brass,(radians(90),0,0))
torus('Blue energy ring',portal_center,1.92,.075,cyan,(radians(90),0,0))
torus('Inner gold ring',portal_center,1.55,.035,gold,(radians(90),0,0))
# vertical stone gate frame
for x in [-2.45,2.45]:
    cube('Gate upright',(x,3.25,2.8),(.45,.7,5.8),stone,.13)
cube('Gate lintel',(0,3.25,5.65),(5.3,.7,.5),stone,.12)

# Explorer facing the portal; intentionally simplified blockout proportions
# Boots and legs
for x in [-.38,.38]:
    uv('Boot',(x,-.35,.22),(.34,.58,.22),dark)
    leg=cube('Trouser leg',(x,-.12,.85),(.42,.48,1.25),dark,.16)
# torso + cloak silhouette
uv('Torso',(0,-.05,1.95),(.78,.48,1.0),dark)
# cloak as tapered cone, hooded shoulder mantle
bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=1.05, radius2=.48, depth=2.2, location=(0,.2,1.55))
cloak=smooth(bpy.context.object,dark); cloak.name='Long hooded cloak'
uv('Shoulder mantle',(0,.05,2.55),(.85,.52,.45),dark)
# backpack
cube('Expedition backpack',(0,.48,2.2),(.92,.42,1.25),leather,.18)
for x in [-.34,.34]:
    cube('Backpack strap',(x,.245,2.25),(.12,.08,1.15),brass,.035)
cube('Backpack top flap',(0,.48,2.83),(.72,.48,.18),leather,.08)
# head, hood, face, beard; 3/4 identity cue in this previs
uv('Head',(0,-.12,3.05),(.43,.4,.56),skin)
uv('Deep hood',(0,.05,3.25),(.57,.48,.68),dark)
uv('Beard',(0,-.46,2.82),(.31,.16,.3),dark)
uv('Nose',(0,-.53,3.07),(.09,.11,.16),skin)
# arms reaching toward compass
for sign in [-1,1]:
    upper=uv('Sleeve',(sign*.68,-.05,2.15),(.26,.3,.7),dark); upper.rotation_euler[1]=sign*radians(25)
    fore=uv('Forearm guard',(sign*.95,-.36,1.78),(.2,.23,.55),leather); fore.rotation_euler[1]=sign*radians(35)
    uv('Glove',(sign*1.1,-.52,1.42),(.22,.2,.2),dark)

# compass in foreground
cpos=(0,-2.25,.12)
cyl('Compass brass body',cpos,.72,.18,brass)
torus('Compass raised rim',(0,-2.25,.23),.61,.055,gold)
cyl('Compass luminous face',(0,-2.25,.225),.51,.025,cyan)
uv('Compass central jewel',(0,-2.25,.27),(.13,.13,.06),gold)
# compass needle
needle=cube('Compass needle',(0,-2.25,.31),(.06,.76,.035),gold,.02)
needle.rotation_euler[2]=radians(28)

# floating dust / sparks
for i in range(65):
    x=random.uniform(-5,5); y=random.uniform(-2,5); z=random.uniform(.3,5.5)
    p=uv('Floating time particle',(x,y,z),(.025,.025,.025),gold if i%3==0 else cyan)

# Lighting
area('Cool moon key',(0,-4,9),1700,(.22,.48,1),7,(0,1,1))
area('Warm portal bounce',(0,2,5),1300,(1,.32,.07),4,(0,-1,1))
area('Explorer rim',(-4,-1,5),900,(.08,.35,1),3,(0,0,2))
# camera: vertical portrait, slow push in
bpy.ops.object.camera_add(location=(0,-12,5.2)); cam=bpy.context.object; cam.name='Cinematic vertical camera'
point(cam,(0,.7,2.25)); cam.data.lens=42; scene.camera=cam
cam.location=(0,-12,5.2); cam.keyframe_insert(data_path='location',frame=1)
cam.location=(0,-10.8,4.8); cam.keyframe_insert(data_path='location',frame=144)
# portal rings pulse and rotate
for ob in [bpy.data.objects.get('Blue energy ring'),bpy.data.objects.get('Inner gold ring')]:
    ob.rotation_euler[1]=0; ob.keyframe_insert(data_path='rotation_euler',frame=1)
    ob.rotation_euler[1]=radians(360); ob.keyframe_insert(data_path='rotation_euler',frame=144)
scene.frame_set(1)
# cinematic settings
scene.view_settings.view_transform='AgX'
scene.render.image_settings.color_mode='RGB'
scene.render.filepath='/content/btf_frames/frame_'
scene.render.resolution_percentage=65
# use Eevee for speed; fall back handled by caller if unavailable
try: scene.render.engine='BLENDER_EEVEE_NEXT'
except: pass
bpy.ops.wm.save_as_mainfile(filepath='/content/btf_motion_test.blend')
bpy.ops.render.render(animation=True)
