import bpy, os, json, math
from mathutils import Vector
from mathutils.kdtree import KDTree
OUT=os.environ.get("BTF_OUT","artifacts/hero-mpfb2")
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT,"BTF_Explorer_BASE_RIG_PROTOTYPE.blend"))
human=bpy.data.objects.get("BTF_Explorer_BaseMesh"); rig=bpy.data.objects.get("BTF_Explorer_Rig")
if not human or not rig: raise RuntimeError("Base mesh or rig missing")
bpy.context.view_layer.update()
bb=[human.matrix_world@Vector(c) for c in human.bound_box]
lo=min(v.z for v in bb); hi=max(v.z for v in bb); h=hi-lo
cx=sum(v.x for v in bb)/8; cy=sum(v.y for v in bb)/8
w=max(max(v.x for v in bb)-min(v.x for v in bb),h*.22); d=max(max(v.y for v in bb)-min(v.y for v in bb),h*.12)
def material(n,c,metal=0):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*c,1); p.inputs["Metallic"].default_value=metal
 return m
cloth=material("BTF Weathered Charcoal Brown",(0.11,.075,.05)); trim=material("BTF Leather Seams",(.22,.14,.08))
pants=material("BTF Utility Fabric",(.035,.045,.055)); boots=material("BTF Hiking Boots",(.025,.03,.035))
hair=material("BTF Black Hair",(.012,.009,.008)); pack=material("BTF Expedition Pack",(.06,.045,.032))
brass=material("BTF Aged Brass",(.48,.29,.09),.65); glass=material("BTF Compass Glass",(.06,.22,.25),.3)
made=[]
def cube(n,loc,scale,ma):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.dimensions=scale
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.name=n; o.data.materials.append(ma)
 bevel=o.modifiers.new("Soft edges","BEVEL"); bevel.width=.025; bevel.segments=2
 o.modifiers.new("Weighted normals","WEIGHTED_NORMAL"); o.parent=rig; made.append(n); return o
def ball(n,loc,scale,ma):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=loc); o=bpy.context.object; o.scale=scale
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.name=n; o.data.materials.append(ma); o.parent=rig; made.append(n); return o
zs=lo+h*.80; waist=lo+h*.53
# Soft fitted forms replace the previous hard rectangular blockout.
ball("BTF Hair Crown",(cx,cy,hi-h*.018),(w*.12,d*.12,h*.025),hair)
ball("BTF Tailored Travel Jacket",(cx,cy,zs-h*.145),(w*.205,d*.19,h*.125),cloth)
ball("BTF Raised Jacket Collar",(cx,cy,zs-h*.015),(w*.15,d*.19,h*.025),trim)
# Narrow leather front plackets read as garment construction, not box geometry.
for side in (-1,1):
 ball("BTF Jacket Front Seam "+str(side),(cx+side*w*.115,cy-d*.258,zs-h*.16),(w*.008,d*.008,h*.10),trim)
for side in (-1,1):
 x=cx+side*w*.225
 ball("BTF Tailored Sleeve "+str(side),(x,cy,zs-h*.16),(w*.06,d*.075,h*.12),cloth)
 ball("BTF Utility Trouser "+str(side),(cx+side*w*.135,cy,waist-h*.16),(w*.075,d*.12,h*.16),pants)
 ball("BTF Hiking Boot "+str(side),(cx+side*w*.135,cy-d*.085,lo+h*.045),(w*.085,d*.14,h*.04),boots)
 ball("BTF Backpack Strap "+str(side),(cx+side*w*.16,cy-d*.255,zs-h*.12),(w*.014,d*.012,h*.10),trim)
ball("BTF Expedition Backpack",(cx,cy+d*.29,zs-h*.09),(w*.13,d*.11,h*.10),pack)
ball("BTF Left Wristwatch",(cx-w*.23,cy-d*.25,zs-h*.25),(w*.05,d*.05,h*.018),boots)
p=(cx+w*.10,cy-d*.30,zs-h*.08)
ball("BTF Brass Compass Case",p,(w*.07,d*.04,h*.032),brass)
ball("BTF Compass Glass",(p[0],p[1]-.012,p[2]),(w*.052,.008,h*.023),glass)
cube("BTF Compass Needle",(p[0],p[1]-.02,p[2]),(w*.012,.004,h*.032),brass)
for o in bpy.context.scene.objects:
 if o.name.startswith("BTF ") and o.parent is None: o.parent=rig

# Transfer the MPFB2 body's nearest-surface vertex weights to wardrobe meshes.
# This gives the fitted blockout a real deformation path instead of merely
# parenting rigid geometry to the armature. It remains a candidate, not approval.
tree=KDTree(len(human.data.vertices))
for vertex in human.data.vertices:
 tree.insert(human.matrix_world @ vertex.co, vertex.index)
tree.balance()
weight_report={}
deform_prefixes=(
 "BTF Hair Crown", "BTF Tailored Travel Jacket", "BTF Raised Jacket Collar",
 "BTF Jacket Front Seam", "BTF Tailored Sleeve", "BTF Utility Trouser",
 "BTF Hiking Boot", "BTF Backpack Strap"
)
for obj in bpy.context.scene.objects:
 if not obj.name.startswith(deform_prefixes) or obj.type!="MESH":
  continue
 group_map={}
 weighted_vertices=0
 for vertex in obj.data.vertices:
  world_position=obj.matrix_world @ vertex.co
  _co, source_index, _distance=tree.find(world_position)
  source_vertex=human.data.vertices[source_index]
  assigned=False
  for assignment in source_vertex.groups:
   source_group=human.vertex_groups[assignment.group]
   target_group=group_map.get(source_group.name)
   if target_group is None:
    target_group=obj.vertex_groups.get(source_group.name) or obj.vertex_groups.new(name=source_group.name)
    group_map[source_group.name]=target_group
   target_group.add([vertex.index], assignment.weight, "REPLACE")
   assigned=True
  if assigned: weighted_vertices+=1
 modifier=obj.modifiers.new("BTF MPFB2 Weight-Transferred Deform","ARMATURE")
 modifier.object=rig
 modifier.use_deform_preserve_volume=True
 ratio=weighted_vertices/max(1,len(obj.data.vertices))
 weight_report[obj.name]={"weighted_vertices":weighted_vertices,"total_vertices":len(obj.data.vertices),"coverage":round(ratio,3),"groups":len(group_map)}
 if ratio<0.8:
  raise RuntimeError("Insufficient transferred rig weights for %s: %.1f%%"%(obj.name,ratio*100))

blend=os.path.join(OUT,"BTF_Explorer_BASE_RIG_PROTOTYPE.blend"); bpy.ops.wm.save_as_mainfile(filepath=blend)
bpy.ops.object.select_all(action="DESELECT")
for n in made: bpy.data.objects[n].select_set(True)
human.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,"BTF_Explorer_DRESSED_CANDIDATE.glb"),export_format="GLB",use_selection=True,export_animations=True)
scene=bpy.context.scene
available_engines=set(bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys())
scene.render.engine=next((engine for engine in ("BLENDER_EEVEE_NEXT","BLENDER_EEVEE","BLENDER_WORKBENCH") if engine in available_engines),"BLENDER_WORKBENCH")
scene.render.resolution_x=512; scene.render.resolution_y=682
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene.render.resolution_percentage=100
scene.render.film_transparent=False
target=Vector((cx,cy,(lo+hi)/2)); cam=scene.camera; os.makedirs(os.path.join(OUT,"turnaround"),exist_ok=True)
for name,a in [("front",0),("three_quarter",.61),("profile",math.pi/2),("rear",math.pi)]:
 cam.location=(cx+math.sin(a)*h*2.6,cy-math.cos(a)*h*2.6,target.z+h*.08); cam.rotation_euler=(target-Vector(cam.location)).to_track_quat("-Z","Y").to_euler()
 scene.render.filepath=os.path.join(OUT,"turnaround",name+".png"); bpy.ops.render.render(write_still=True)
report={"status":"WEIGHT_TRANSFERRED_WARDROBE_BLOCKOUT_NOT_APPROVED","approval":"NOT_APPROVED_FOR_EPISODE_USE","objects":made,"skin_weight_transfer":weight_report,"limitations":["proportion-refined procedural wardrobe candidate; not final sculpted garments","nearest-surface weight transfer is a first-pass bind and must pass pose/deformation review","props still require correct bone attachment and hand interaction","needs visual review and approval"]}
json.dump(report,open(os.path.join(OUT,"dressed-build-report.json"),"w"),indent=2)
print("BTF_DRESSED_BUILD="+json.dumps(report))
