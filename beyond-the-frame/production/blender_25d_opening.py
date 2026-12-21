# Blender background script: free, deterministic 2.5D proof-of-pipeline for Episode 001.
# Run: blender -b -noaudio --python production/blender_25d_opening.py -- --out /tmp/btf-opening
import bpy, math, os, sys
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
out="/tmp/btf-opening"
if "--out" in args: out=args[args.index("--out")+1]
os.makedirs(out,exist_ok=True)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
# Blender 5.0 exposes BLENDER_EEVEE in its engine enum.
s.render.engine="BLENDER_WORKBENCH"
s.display.shading.light="STUDIO"
s.display.shading.studio_light="paint.sl"
s.display.shading.color_type="MATERIAL"
s.display.shading.show_shadows=True
s.display.shading.show_cavity=True
s.display.shading.cavity_type="BOTH"
s.display.shading.cavity_ridge_factor=1.2
s.display.shading.cavity_valley_factor=1.0
s.render.resolution_x=640; s.render.resolution_y=360; s.render.resolution_percentage=100
s.render.fps=24; s.frame_start=1; s.frame_end=96
s.world.color=(0.025,0.025,0.035)
def mat(name,color,metal=0,rough=.7,emission=None):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*color,1); p.inputs["Metallic"].default_value=metal; p.inputs["Roughness"].default_value=rough
 if emission:
  p.inputs["Emission Color"].default_value=(*color,1); p.inputs["Emission Strength"].default_value=emission
 return m
sand=mat("Burnished ochre sand",(0.22,.105,.045)); dune=mat("Dune shadow",(.095,.052,.035)); brass=mat("Aged brass",(.48,.26,.075),.78,.28); dark=mat("Explorer silhouette",(.018,.022,.026),.1,.6); cyan=mat("Anomaly cyan",(.015,.48,.72),.1,.3,3.5); stone=mat("Ancient stone",(.075,.085,.09),.2,.8)
def cube(name,loc,scale,material,bevel=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(material)
 if bevel: mod=o.modifiers.new("Soft worn edges","BEVEL"); mod.width=bevel; mod.segments=3
 return o
def uv(name,loc,scale,material):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=1,location=loc); o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(material); bpy.ops.object.shade_smooth(); return o
# layered desert planes
cube("Endless desert",(0,0,-.45),(30,30,.7),sand)
for i in range(7):
 y=2+i*2.1
 o=uv("Distant dune %02d"%i,(0,y,-.55),(12,1.5+i*.18,1.1+i*.08),dune if i%2 else sand)
# horizon monoliths
for x,h in [(-7,2.6),(-5,1.7),(6,2.2),(8,3.1)]:
 cube("Buried standing stone",(x,5,-.05),(.45,.65,h),stone,.12)
# Stylized 2.5D explorer proxy: readable travel outfit, still NOT the canonical face asset.
jacket=mat("Explorer charcoal-brown field jacket",(.12,.075,.045),.05,.82)
trousers=mat("Explorer dark olive utility trousers",(.075,.09,.055),0,.9)
skin=mat("Warm olive skin",(.38,.22,.14),0,.8)
hair=mat("Black wavy hair",(.012,.009,.008),0,.95)
boots=mat("Dark hiking boots",(.025,.03,.028),.05,.85)
strap=mat("Canvas backpack and straps",(.09,.055,.03),0,.95)
def rod(name,p1,p2,r,material):
 mid=(Vector(p1)+Vector(p2))/2
 vec=Vector(p2)-Vector(p1)
 bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=r,depth=vec.length,location=mid)
 o=bpy.context.object; o.name=name; o.data.materials.append(material)
 o.rotation_euler=vec.to_track_quat("Z","Y").to_euler()
 bevel=o.modifiers.new("Soft cloth edges","BEVEL"); bevel.width=min(r*.35,.06); bevel.segments=2
 return o
# Backpack sits behind the torso; straps remain visible over the jacket.
cube("Explorer canvas backpack",(-.12,-.82,.12),(.62,.30,.86),strap,.14)
# Torso and layered jacket silhouette.
torso=uv("Explorer field jacket",(0,-1.08,.03),(.52,.34,.72),jacket); torso.rotation_euler[1]=-.12
cube("Jacket front panel",(.12,-1.405,.10),(.36,.035,.78),jacket,.045)
rod("Left backpack strap",(-.32,-1.34,.55),(-.25,-1.40,-.30),.055,strap)
rod("Right backpack strap",(.27,-1.34,.55),(.30,-1.40,-.30),.055,strap)
# Raised collar and shoulder seams.
rod("Raised jacket collar",(-.22,-1.38,.62),(.20,-1.38,.62),.09,jacket)
# Head, neck and hair mass; intentionally generic until the approved reference is rebuilt.
uv("Explorer neck",(0,-1.08,.72),(.17,.18,.22),skin)
uv("Explorer face",(0,-1.12,1.02),(.29,.27,.38),skin)
uv("Explorer swept black hair",(-.025,-1.10,1.29),(.32,.29,.20),hair)
uv("Explorer hair side lock",(-.25,-1.20,1.12),(.10,.18,.24),hair)
uv("Explorer hair rear lock",(.22,-.92,1.10),(.12,.18,.25),hair)
# Beard shadow and nose add a readable profile without claiming a final likeness.
uv("Short beard silhouette",(0,-1.34,.88),(.23,.075,.13),hair)
uv("Nose",(0,-1.385,1.02),(.055,.065,.09),skin)
# Utility trousers, bent knees and hiking boots.
rod("Left utility trouser",(-.22,-1.10,-.35),(-.48,-1.12,-.95),.16,trousers)
rod("Right utility trouser",(.20,-1.10,-.35),(.42,-1.10,-.88),.16,trousers)
uv("Left hiking boot",(-.50,-1.22,-.99),(.25,.34,.13),boots)
uv("Right hiking boot",(.45,-1.20,-.93),(.25,.34,.13),boots)
# Reaching arm toward the compass, with sleeve and hand.
rod("Explorer right jacket sleeve",(.32,-1.10,.35),(.83,-.72,.03),.14,jacket)
uv("Explorer right hand",(.92,-.67,.02),(.13,.12,.11),skin)
rod("Explorer left jacket sleeve",(-.36,-1.10,.32),(-.62,-.82,-.03),.13,jacket)
uv("Explorer left hand",(-.66,-.78,-.08),(.11,.12,.10),skin)
# Small field details: chest pocket and belt.
cube("Jacket chest pocket",(.20,-1.435,.28),(.18,.035,.20),strap,.025)
cube("Explorer utility belt",(0,-1.39,-.38),(.70,.06,.09),strap,.025)
# large readable brass compass prop
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=.72, depth=.16, location=(1.35,-.35,-.15)); comp=bpy.context.object; comp.name="Hero brass compass"; comp.data.materials.append(brass)
for v in comp.data.polygons: v.use_smooth=True
bpy.ops.mesh.primitive_torus_add(major_radius=.68,minor_radius=.055,major_segments=96,minor_segments=12,location=(1.35,-.35,-.055)); bpy.context.object.data.materials.append(brass)
# glass face + star needle
uv("Compass glass",(1.35,-.35,-.055),(.59,.59,.035),mat("Smoked compass glass",(.018,.07,.09),.3,.18,.25))
needle=cube("Star needle",(1.35,-.35,.0),(.08,.82,.035),cyan,.015); needle.rotation_euler[2]=.42
uv("Needle pivot",(1.35,-.35,.025),(.09,.09,.05),brass)
# faint emerging circular anomaly, not a full portal
bpy.ops.mesh.primitive_torus_add(major_radius=2.0,minor_radius=.035,major_segments=128,minor_segments=8,location=(0,3,-.08),rotation=(math.pi/2,0,0)); ring=bpy.context.object; ring.name="First anomaly ring"; ring.data.materials.append(cyan)
# camera
bpy.ops.object.camera_add(location=(5,-11,5.0)); cam=bpy.context.object; cam.rotation_euler=(Vector((0,1,0.15))-cam.location).to_track_quat("-Z","Y").to_euler(); cam.data.lens=48; s.camera=cam
# light
bpy.ops.object.light_add(type="AREA",location=(-4,-3,8)); key=bpy.context.object; key.data.energy=1700; key.data.shape="DISK"; key.data.size=8; key.rotation_euler=(Vector((0,0,0))-key.location).to_track_quat("-Z","Y").to_euler()
bpy.ops.object.light_add(type="POINT",location=(1.35,-.3,.5)); glow=bpy.context.object; glow.data.energy=90; glow.data.color=(.02,.5,1); glow.data.shadow_soft_size=1
s.view_settings.view_transform="Standard"
# Keep the default display look for compatibility across packaged Blender builds.
# restrained slow camera push, focus is the compass
cam.keyframe_insert(data_path="location",frame=1); cam.location.x=4.2; cam.location.y=-9.5; cam.keyframe_insert(data_path="location",frame=96)
# Blender default keyframe interpolation is retained for API compatibility.
s.render.image_settings.file_format="PNG"; s.render.filepath=os.path.join(out,"frame_")
# Render the complete PNG sequence; workflow encodes it only after validating frames.
s.render.filepath=os.path.join(out,"frame_"); bpy.ops.render.render(animation=True)
frames=[name for name in os.listdir(out) if name.startswith("frame_") and name.endswith(".png")]
if len(frames) != 96:
 raise RuntimeError("Expected 96 PNG frames, found %d" % len(frames))
print("BTF_25D_RENDER_COMPLETE",out)

# CI headless compatibility: EGL runtime is installed by free-25d-opening workflow.
