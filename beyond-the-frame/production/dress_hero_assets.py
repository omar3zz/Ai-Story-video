"""Build a fitted, deformable wardrobe candidate from the MPFB2 base mesh.

This replaces primitive body-shaped wardrobe blobs with extracted garment shells.
It is still a candidate and must pass visual + pose review before episode use.
"""
import bpy, os, json, math, hashlib
from mathutils import Vector
from mathutils.kdtree import KDTree

OUT=os.environ.get("BTF_OUT","artifacts/hero-mpfb2")
BASE=os.path.join(OUT,"BTF_Explorer_BASE_RIG_PROTOTYPE.blend")
bpy.ops.wm.open_mainfile(filepath=BASE)
human=bpy.data.objects.get("BTF_Explorer_BaseMesh")
rig=bpy.data.objects.get("BTF_Explorer_Rig")
if not human or not rig: raise RuntimeError("MPFB2 base mesh or Rigify armature missing")
bpy.context.view_layer.update()
coords=[v.co.copy() for v in human.data.vertices]
lo=min(v.z for v in coords); hi=max(v.z for v in coords); h=hi-lo
if h<=0: raise RuntimeError("Invalid base human bounds")

def mat(name,color,metal=0.0,rough=.72):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Metallic"].default_value=metal
    p.inputs["Roughness"].default_value=rough
    return m

skin=mat("BTF Explorer warm olive skin",(0.31,.17,.105),0,.82)
cloth=mat("BTF Explorer weathered charcoal umber jacket",(.105,.067,.045),0,.9)
pants=mat("BTF Explorer dark utility fabric",(.025,.032,.042),0,.92)
hair=mat("BTF Explorer natural black hair",(.012,.009,.008),0,.88)
leather=mat("BTF Explorer worn dark leather",(.055,.034,.022),0,.78)
brass=mat("BTF Explorer aged brass",(.48,.29,.085),.72,.28)
glass=mat("BTF Explorer compass glass",(.025,.16,.19),.38,.2)
sole=mat("BTF Explorer boot rubber",(.012,.015,.018),0,.88)

# Give the base mesh a consistent olive skin material.
human.data.materials.clear()
human.data.materials.append(skin)

# Build a shell from the actual MPFB2 surface, offset slightly outwards.
# The original face topology is retained, so garment surfaces follow the body.
def garment_shell(name,z0,z1,material,offset=.012):
    selected=[]
    for poly in human.data.polygons:
        center=sum((human.data.vertices[i].co for i in poly.vertices),Vector())/len(poly.vertices)
        ratio=(center.z-lo)/h
        if z0<=ratio<=z1:
            selected.append(poly)
    if len(selected)<30:
        raise RuntimeError("%s region too small: %d faces"%(name,len(selected)))
    used=sorted({i for p in selected for i in p.vertices})
    remap={old:new for new,old in enumerate(used)}
    verts=[]
    for old in used:
        v=human.data.vertices[old]
        verts.append(tuple(v.co+v.normal*offset*h))
    faces=[tuple(remap[i] for i in p.vertices) for p in selected]
    mesh=bpy.data.meshes.new(name+"_Surface")
    mesh.from_pydata(verts,[],faces); mesh.update()
    obj=bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(obj)
    obj.matrix_world=human.matrix_world.copy()
    obj.data.materials.append(material)
    solid=obj.modifiers.new("Tailored fabric thickness","SOLIDIFY")
    solid.thickness=.009*h; solid.offset=1.0
    solid.use_rim=True
    bevel=obj.modifiers.new("Soft garment edges","BEVEL")
    bevel.width=.0025*h; bevel.segments=2
    obj.modifiers.new("Weighted garment normals","WEIGHTED_NORMAL")
    bind_weights(obj)
    return obj

# Transfer nearest-surface MPFB2 vertex weights to the garment shells.
tree=KDTree(len(human.data.vertices))
for v in human.data.vertices:
    tree.insert(human.matrix_world@v.co,v.index)
tree.balance()
def bind_weights(obj):
    groups={}
    for v in obj.data.vertices:
        world=obj.matrix_world@v.co
        _co,index,_dist=tree.find(world)
        src=human.data.vertices[index]
        for a in src.groups:
            src_group=human.vertex_groups[a.group]
            target=groups.get(src_group.name)
            if target is None:
                target=obj.vertex_groups.new(name=src_group.name); groups[src_group.name]=target
            target.add([v.index],a.weight,"REPLACE")
    mod=obj.modifiers.new("Rigify garment deformation","ARMATURE")
    mod.object=rig; mod.use_deform_preserve_volume=True
    if not groups: raise RuntimeError("No transferred rig weights on "+obj.name)
    return len(groups)

jacket=garment_shell("BTF_TAILORED_TRAVEL_JACKET",.515,.835,cloth,.016)
trousers=garment_shell("BTF_UTILITY_TROUSERS",.105,.535,pants,.013)
hair_cap=garment_shell("BTF_TOSSED_BLACK_HAIR_BASE",.885,1.0,hair,.018)

def rounded_box(name,loc,scale,material,bevel=.04,parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(material)
    b=o.modifiers.new("Rounded sewn edges","BEVEL"); b.width=bevel*h; b.segments=4
    o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    if parent: o.parent=parent
    return o

def uv(name,loc,scale,material,parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth=True
    if parent: o.parent=parent
    return o

# Restrained sewn details, pack, watch and compass are separate reusable props.
center=human.matrix_world@Vector((0,0,lo+h*.70))
w=max(max(v.co.x for v in human.data.vertices)-min(v.co.x for v in human.data.vertices),h*.22)
d=max(max(v.co.y for v in human.data.vertices)-min(v.co.y for v in human.data.vertices),h*.12)
rounded_box("BTF_Expedition_Backpack",(0,d*.46,lo+h*.69),(w*.36,d*.25,h*.22),leather,.035,rig)
for side in (-1,1):
    rounded_box("BTF_Backpack_Strap_"+str(side),(side*w*.105,-d*.29,lo+h*.70),(w*.035,d*.035,h*.22),brass,.012,rig)
    rounded_box("BTF_Jacket_Pocket_"+str(side),(side*w*.12,-d*.31,lo+h*.59),(w*.10,d*.025,h*.075),leather,.009,rig)
# Boot silhouettes with a separate rubber sole and shaped toe volume.
for side in (-1,1):
    x=side*w*.105
    rounded_box("BTF_Hiking_Boot_Sole_"+str(side),(x,-d*.08,lo+h*.025),(w*.16,d*.25,h*.035),sole,.012,rig)
    rounded_box("BTF_Hiking_Boot_Upper_"+str(side),(x,-d*.035,lo+h*.065),(w*.145,d*.17,h*.075),leather,.022,rig)
# Left-wrist watch and hand compass, both deliberately small and consistent.
uv("BTF_Left_Wristwatch",( -w*.22,-d*.30,lo+h*.70),(w*.035,d*.025,h*.014),brass,rig)
uv("BTF_Brass_Compass_Case",(w*.10,-d*.34,lo+h*.75),(w*.055,d*.025,h*.032),brass,rig)
uv("BTF_Compass_Glass",(w*.10,-d*.365,lo+h*.75),(w*.044,d*.008,h*.025),glass,rig)
rounded_box("BTF_Compass_Star_Needle",(w*.10,-d*.375,lo+h*.75),(w*.008,.004,h*.035),brass,.002,rig)

# Curved hair clumps give the scalp a tousled silhouette without a hat shape.
def hair_lock(name,points):
    curve=bpy.data.curves.new(name,"CURVE"); curve.dimensions="3D"; curve.bevel_depth=.006*h; curve.bevel_resolution=3
    spline=curve.splines.new("BEZIER"); spline.bezier_points.add(len(points)-1)
    for p,co in zip(spline.bezier_points,points):
        p.co=co; p.handle_left_type="AUTO"; p.handle_right_type="AUTO"
    obj=bpy.data.objects.new(name,curve); bpy.context.collection.objects.link(obj); obj.data.materials.append(hair); obj.parent=rig
    return obj
for i in range(9):
    x=(-.38+i*.095)*w
    z=hi-h*.012
    hair_lock("BTF_Tousled_Hair_Lock_%02d"%i,[(x,d*.01,z),(x*.92,-d*.025,z+h*.012),(x*.75,-d*.07,z-h*.004)])

# Neutral cinematic studio for visual review.
scene=bpy.context.scene
scene.render.engine="BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
scene.render.resolution_x=720; scene.render.resolution_y=960; scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"; scene.render.fps=24
scene.view_settings.view_transform="Standard"
scene.view_settings.look="Medium High Contrast"
target=Vector((0,0,lo+h*.52))
if scene.camera is None:
    bpy.ops.object.camera_add(location=(0,-h*3,h*.65)); scene.camera=bpy.context.object
cam=scene.camera; cam.data.lens=55
def aim(obj,point): obj.rotation_euler=(Vector(point)-obj.location).to_track_quat("-Z","Y").to_euler()
for name,loc,power,size in [("BTF_Key",(h,-h*1.5,h*1.6),1150,h*.9),("BTF_Fill",(-h,-h,h*.7),650,h*.8),("BTF_Rim",(h*.6,h*1.3,h*1.4),1500,h*.7)]:
    data=bpy.data.lights.new(name,"AREA"); data.energy=power; data.shape="DISK"; data.size=size
    obj=bpy.data.objects.new(name,data); bpy.context.collection.objects.link(obj); obj.location=loc; aim(obj,target)
world=scene.world
if world:
    world.use_nodes=True; world.node_tree.nodes["Background"].inputs["Color"].default_value=(.018,.025,.04,1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value=.45
turn=os.path.join(OUT,"turnaround"); os.makedirs(turn,exist_ok=True)
for name,angle in [("front",0),("three_quarter",.61),("profile",math.pi/2),("rear",math.pi)]:
    cam.location=(math.sin(angle)*h*2.8,-math.cos(angle)*h*2.8,target.z+h*.08); aim(cam,target)
    scene.render.filepath=os.path.join(turn,name+".png"); bpy.ops.render.render(write_still=True)

# Save editable project and GLB. This remains an unapproved candidate.
blend=os.path.join(OUT,"BTF_Explorer_DRESSED_CANDIDATE.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend)
bpy.ops.object.select_all(action="DESELECT")
for obj in [human,rig,jacket,trousers,hair_cap]:
    obj.select_set(True)
bpy.context.view_layer.objects.active=rig
glb=os.path.join(OUT,"BTF_Explorer_DRESSED_CANDIDATE.glb")
bpy.ops.export_scene.gltf(filepath=glb,export_format="GLB",use_selection=True,export_animations=True)
def sha256(path):
    digest=hashlib.sha256()
    with open(path,"rb") as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b""): digest.update(chunk)
    return digest.hexdigest()

view_files={name:os.path.join(turn,name+".png") for name in ("front","three_quarter","profile","rear")}
files=[blend,glb]+list(view_files.values())
report={"status":"FITTED_GARMENT_SHELL_CANDIDATE_NOT_APPROVED","approval":"NOT_APPROVED_FOR_EPISODE_USE","identity":"BTF-EXPLORER-2069","geometry":{"body_vertices":len(human.data.vertices),"jacket_faces":len(jacket.data.polygons),"trouser_faces":len(trousers.data.polygons),"hair_cap_faces":len(hair_cap.data.polygons)},"required_review":["front/three-quarter/profile/rear visual continuity","face and hair match identity bible","jacket and trousers silhouette/material quality","backpack/watch/compass positioning","shoulder/elbow/hip/knee deformation poses","no clipping or exposed base mesh"],"artifacts":{os.path.relpath(path,OUT):{"bytes":os.path.getsize(path),"sha256":sha256(path)} for path in files}}
with open(os.path.join(OUT,"dressed-build-report.json"),"w",encoding="utf-8") as f: json.dump(report,f,indent=2)
print("BTF_DRESSED_BUILD="+json.dumps(report))
