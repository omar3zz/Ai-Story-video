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
# explorer graphic silhouette, deliberate non-canonical proxy
uv("Explorer head",(0.15,-1.05,.65),(.34,.34,.42),dark)
body=uv("Explorer jacket torso",(0,-1.1,.0),(.48,.35,.72),dark); body.rotation_euler[1]=-.2
# bent legs
for x,ang in [(-.25,-.6),(.28,.85)]:
 leg=cube("Kneeling trouser silhouette",(x,-1.12,-.58),(.25,.28,.95),dark,.09); leg.rotation_euler[1]=ang
# arms reach toward compass
arm=cube("Reaching arm",(.58,-.72,-.02),(.9,.2,.2),dark,.08); arm.rotation_euler[1]=-.25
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
