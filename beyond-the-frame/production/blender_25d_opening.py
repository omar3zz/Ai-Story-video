# Blender background script: free 2.5D environment/prop proof for Episode 001.
# This is deliberately NOT a character or final-episode render.
# Run: blender -b --python production/blender_25d_opening.py -- --out /tmp/btf-opening
import bpy, math, os, sys
from mathutils import Vector

args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
out="/tmp/btf-opening"
if "--out" in args: out=args[args.index("--out")+1]
os.makedirs(out,exist_ok=True)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine="BLENDER_WORKBENCH"
scene.display.shading.light="STUDIO"
scene.display.shading.studio_light="paint.sl"
scene.display.shading.color_type="MATERIAL"
scene.display.shading.show_shadows=True
scene.display.shading.show_cavity=True
scene.display.shading.cavity_type="BOTH"
scene.display.shading.cavity_ridge_factor=1.35
scene.display.shading.cavity_valley_factor=1.15
scene.display.shading.show_specular_highlight=True
scene.render.resolution_x=1280; scene.render.resolution_y=720; scene.render.resolution_percentage=100
scene.render.fps=24; scene.frame_start=1; scene.frame_end=192
scene.world.color=(0.012,0.016,0.025)
scene.view_settings.view_transform="Standard"
scene.view_settings.view_transform="Standard"

def mat(name,color,metal=0.0,rough=.7,emission=0.0):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
 bs=m.node_tree.nodes.get("Principled BSDF")
 if bs:
  bs.inputs["Base Color"].default_value=(*color,1)
  bs.inputs["Metallic"].default_value=metal
  bs.inputs["Roughness"].default_value=rough
  if emission:
   if "Emission Color" in bs.inputs: bs.inputs["Emission Color"].default_value=(*color,1)
   elif "Emission" in bs.inputs: bs.inputs["Emission"].default_value=(*color,1)
   bs.inputs["Emission Strength"].default_value=emission
 return m

sand=mat("01 | wind-polished ochre",(.24,.125,.061))
sand_hi=mat("02 | warm dune crest",(.36,.205,.105))
shadow=mat("03 | deep desert shadow",(.055,.038,.032))
stone=mat("04 | weathered basalt",(.075,.085,.092),.12,.88)
stone_edge=mat("05 | cut stone edges",(.16,.15,.13),.18,.72)
brass=mat("06 | aged compass brass",(.48,.275,.085),.82,.26)
gold=mat("07 | engraved brass",(.78,.53,.20),.72,.3)
glass=mat("08 | smoked compass glass",(.012,.055,.071),.4,.16,.18)
cyan=mat("09 | restrained anomaly cyan",(.015,.38,.62),.15,.26,2.2)
black=mat("10 | compass dark enamel",(.018,.022,.024),.35,.3)

def smooth(obj):
 if obj.type=="MESH":
  for poly in obj.data.polygons: poly.use_smooth=True
 return obj

def cube(name,loc,scale,material,bevel=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
 o=bpy.context.object; o.name=name; o.dimensions=scale
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.data.materials.append(material)
 if bevel:
  mod=o.modifiers.new("worn rounded edges","BEVEL"); mod.width=bevel; mod.segments=3
  o.modifiers.new("weighted corner normals","WEIGHTED_NORMAL")
 return o

def uv(name,loc,scale,material):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=1,location=loc)
 o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(material)
 return smooth(o)

def cylinder(name,loc,radius,depth,material,vertices=96):
 bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=radius,depth=depth,location=loc)
 o=bpy.context.object; o.name=name; o.data.materials.append(material)
 bevel=o.modifiers.new("machined edge glint","BEVEL"); bevel.width=min(depth*.18,.035); bevel.segments=3
 o.modifiers.new("weighted normals","WEIGHTED_NORMAL")
 return o

def torus(name,loc,major,minor,material,rotation=(0,0,0)):
 bpy.ops.mesh.primitive_torus_add(major_radius=major,minor_radius=minor,major_segments=128,minor_segments=16,location=loc,rotation=rotation)
 o=bpy.context.object; o.name=name; o.data.materials.append(material); return smooth(o)

def rod(name,a,b,r,material):
 mid=(Vector(a)+Vector(b))/2; vec=Vector(b)-Vector(a)
 bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=r,depth=vec.length,location=mid)
 o=bpy.context.object; o.name=name; o.data.materials.append(material)
 o.rotation_euler=vec.to_track_quat("Z","Y").to_euler()
 bevel=o.modifiers.new("soft edge","BEVEL"); bevel.width=min(r*.2,.018); bevel.segments=2
 return o

# Desert stage: broad planes and layered dune ridges give depth without a flat graphic backdrop.
cube("continuous desert floor",(0,1,-.52),(42,42,.8),sand)
for i in range(9):
 y=2.5+i*2.15
 ridge=uv("dune ridge %02d"%i,(0,y,-.42),(15.5,1.25+i*.08,.72+i*.035),sand_hi if i%3==0 else (sand if i%2 else shadow))
 ridge.rotation_euler[1]=(-1 if i%2 else 1)*.035
# distant broken monoliths on the horizon
for i,(x,h) in enumerate([(-10,2.8),(-7.6,1.8),(-5.4,2.35),(6.4,2.0),(8.7,3.0),(11,1.7)]):
 o=cube("horizon monolith %02d"%i,(x,8,-.1),(.5,.55,h),stone,.12)
 o.rotation_euler[1]=(i%2-.5)*.12
# partial buried stone circle, with individual blocks
for i in range(12):
 a=2*math.pi*i/12
 x=2.35*math.cos(a); y=1.8+2.35*math.sin(a)
 block=cube("buried circle stone %02d"%i,(x,y,-.04),(.72,.38,.42),stone_edge,.07)
 block.rotation_euler[2]=-a
# central engraved star platform
cylinder("central basalt seal",(0,1.8,.06),.78,.16,stone)
torus("seal outer brass inlay",(0,1.8,.15),.61,.018,gold)
# compass rests in foreground as hero prop, with legible layered construction
cx,cy,cz=0.0,-1.15,.33
cylinder("compass lower brass case",(cx,cy,cz),.88,.22,brass)
torus("raised brass bezel",(cx,cy,cz+.13),.82,.055,gold)
cylinder("black enamel dial",(cx,cy,cz+.13),.755,.035,black)
cylinder("smoked glass dial",(cx,cy,cz+.16),.70,.022,glass)
torus("inner engraved dial ring",(cx,cy,cz+.178),.62,.012,gold)
# 48 fine radial dial marks; every sixth mark is longer
for i in range(48):
 a=2*math.pi*i/48
 r0=.56; r1=.62 if i%6==0 else .585
 x0=cx+r0*math.sin(a); y0=cy+r0*math.cos(a)
 x1=cx+r1*math.sin(a); y1=cy+r1*math.cos(a)
 rod("dial engraving %02d"%i,(x0,y0,cz+.196),(x1,y1,cz+.196),.008,gold)
# cardinal markers are simple physical brass pins, no generated text
for i in range(4):
 a=math.pi*i/2
 uv("cardinal pin %d"%i,(cx+.48*math.sin(a),cy+.48*math.cos(a),cz+.205),(.035,.035,.018),gold)
# star-shaped needle with two contrasting tapered arms
needle=uv("north needle hub",(cx,cy,cz+.235),(.075,.075,.035),gold)
north=rod("north star needle",(cx,cy-.48,cz+.24),(cx,cy+.43,cz+.24),.026,cyan)
south=rod("south counter needle",(cx,cy+.43,cz+.24),(cx,cy+.08,cz+.24),.018,gold)
# decorative compass crown and side hinge
torus("compass crown loop",(cx,cy-.89,cz+.03),.12,.025,gold,(math.pi/2,0,0))
cylinder("hinge pin",(cx,cy+.87,cz),.11,.16,gold,48)
# faint cyan line leaves the compass and traces toward the buried seal
for j in range(7):
 t=j/6
 x=(cx*(1-t))+0*t
 y=(cy*(1-t))+1.8*t
 z=.025+0.015*math.sin(t*math.pi)
 uv("anomaly trail %02d"%j,(x,y,z),(.035,.035,.018),cyan)
# rising portal ring behind the stones, deliberately subtle
portal=torus("distant anomaly ring",(0,4.1,.35),1.38,.028,cyan,(math.pi/2,0,0))
portal.scale=(.72,.72,.72)
portal.keyframe_insert(data_path="scale",frame=1)
portal.scale=(1,1,1); portal.keyframe_insert(data_path="scale",frame=192)
# a few suspended dust motes near the anomaly
for i in range(26):
 a=i*2.399963
 r=.45+(i%7)*.17
 z=.25+(i%5)*.19
 o=uv("cyan dust mote %02d"%i,(r*math.cos(a),3.7+r*math.sin(a),z),(.018,.018,.018),cyan)
 o.location.z=z+.14; o.keyframe_insert(data_path="location",frame=1)
 o.location.z=z-.08; o.keyframe_insert(data_path="location",frame=192)
# Back-facing Explorer blocking proxy: composition test only, NOT the approved canonical character.
# Keep face hidden; wardrobe colors and backpack silhouette follow the locked design brief.
jacket=mat("11 | explorer charcoal-brown travel jacket",(.105,.073,.052),.05,.82)
shirt=mat("12 | explorer charcoal shirt",(.025,.031,.035),.02,.86)
trousers=mat("13 | dark olive utility trousers",(.075,.082,.052),.0,.9)
boots=mat("14 | dark hiking boots",(.025,.029,.03),.03,.82)
pack=mat("15 | expedition backpack",(.065,.052,.039),.0,.9)
hair=mat("16 | black wavy hair silhouette",(.012,.012,.013),.0,.95)
# The proxy stands beyond the compass, looking toward the anomaly; camera sees only the back.
hx,hy=1.25,1.75
# boots and legs
for side in (-1,1):
    x=hx+side*.16
    boot=uv("explorer boot proxy",(x,hy-.06,.12),(.15,.27,.12),boots)
    leg=uv("explorer utility trouser leg",(x,hy,.48),(.13,.16,.43),trousers)
# torso and jacket
torso=uv("explorer jacket torso proxy",(hx,hy,1.18),(.34,.22,.48),jacket)
shoulder=uv("explorer shoulder yoke",(hx,hy-.015,1.48),(.39,.23,.18),jacket)
# arms hang naturally at the sides
for side in (-1,1):
    arm=uv("explorer jacket sleeve",(hx+side*.39,hy-.005,1.18),(.14,.17,.39),jacket)
    hand=uv("explorer gloved hand proxy",(hx+side*.40,hy-.025,.79),(.105,.11,.12),boots)
# head and hair remain turned away from camera
neck=uv("explorer neck",(hx,hy,1.68),(.105,.12,.13),shirt)
head=uv("explorer head silhouette",(hx,hy+.015,1.88),(.19,.18,.24),jacket)
capless_hair=uv("explorer black hair silhouette",(hx,hy+.045,2.04),(.205,.19,.14),hair)
# compact expedition pack and visible shoulder straps
backpack=uv("explorer expedition backpack",(hx,hy+.205,1.25),(.29,.16,.39),pack)
for side in (-1,1):
    rod("backpack shoulder strap",(hx+side*.22,hy+.065,1.52),(hx+side*.17,hy-.16,1.02),.035,stone_edge)
# no face, hand-held compass, or final rig is implied by this proxy.
# lighting
bpy.ops.object.light_add(type="AREA",location=(-6,-4,9))
key=bpy.context.object; key.name="low warm desert key"; key.data.energy=1900; key.data.shape="DISK"; key.data.size=9
key.rotation_euler=(Vector((0,1,0))-key.location).to_track_quat("-Z","Y").to_euler()
bpy.ops.object.light_add(type="AREA",location=(4,3,6))
rim=bpy.context.object; rim.name="cool anomaly rim"; rim.data.energy=950; rim.data.color=(.12,.42,.72); rim.data.size=6
rim.rotation_euler=(Vector((0,1,0))-rim.location).to_track_quat("-Z","Y").to_euler()
bpy.ops.object.light_add(type="POINT",location=(0,1.8,1.0))
glow=bpy.context.object; glow.name="seal glow"; glow.data.energy=65; glow.data.color=(.02,.38,.8); glow.data.shadow_soft_size=1.4
# camera: close foreground compass, reveal the buried circle and anomaly in the same geography
bpy.ops.object.camera_add(location=(5.4,-10.8,7.1))
camera=bpy.context.object; camera.name="slow cinematic push"
target=Vector((0,1.25,.15))
camera.rotation_euler=(target-camera.location).to_track_quat("-Z","Y").to_euler()
camera.data.lens=48; scene.camera=camera
camera.keyframe_insert(data_path="location",frame=1)
camera.location=(3.2,-8.2,5.1); camera.rotation_euler=(target-camera.location).to_track_quat("-Z","Y").to_euler()
camera.keyframe_insert(data_path="location",frame=192); camera.keyframe_insert(data_path="rotation_euler",frame=192)
# animate compass needle slowly turning, as the anomaly wakes
needle.rotation_euler[2]=-.18; needle.keyframe_insert(data_path="rotation_euler",frame=1)
needle.rotation_euler[2]=.62; needle.keyframe_insert(data_path="rotation_euler",frame=192)
# Blender 4/5 animation curves use action channel bags; default key interpolation is Bezier.
# Avoid legacy Action.fcurves access so the scene remains compatible with Blender 5.x.
scene.render.image_settings.file_format="PNG"
scene.render.image_settings.color_mode="RGB"
scene.render.filepath=os.path.join(out,"frame_")
bpy.ops.render.render(animation=True)
frames=[n for n in os.listdir(out) if n.startswith("frame_") and n.endswith(".png")]
if len(frames)!=192:
 raise RuntimeError("Expected 192 PNG frames, found %d"%len(frames))
print("BTF_25D_ENVIRONMENT_PROOF_COMPLETE",out)
